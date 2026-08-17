from sqlalchemy.orm import Session
from datetime import datetime
from repositories.sale_repo import SaleRepository
from repositories.sale_item_repo import SaleItemRepository
from repositories.batch_repo import BatchRepository
from repositories.product_repo import ProductRepository
from repositories.stock_movement_repo import StockMovementRepository
from schemas.sale import SaleCreate
from utils.invoice import generate_invoice_number
from models.sale import InvoiceStatus
from models.stock_movement import MovementType

class SaleService:
    def __init__(self, db: Session):
        self.sale_repo = SaleRepository(db)
        self.sale_item_repo = SaleItemRepository(db)
        self.batch_repo = BatchRepository(db)
        self.product_repo = ProductRepository(db)
        self.stock_movement_repo = StockMovementRepository(db)

    def create_sale(self, sale_data: SaleCreate, user_id: int):
        total_amount = 0.0
        sale_items_snapshots = []

        for item in sale_data.items:
            product = self.product_repo.get(item.product_id)
            if not product:
                raise ValueError(f"Product ID {item.product_id} not found")

            remaining_qty = item.quantity
            batches = self.batch_repo.get_available_batches(product.id)

            if not batches:
                raise ValueError(f"No stock available for product '{product.name}'")

            for batch in batches:
                if remaining_qty <= 0:
                    break
                if batch.expiry_date < datetime.utcnow():
                    continue

                take = min(remaining_qty, batch.quantity_remaining)
                batch.quantity_remaining -= take
                remaining_qty -= take

                snapshot = {
                    "product_id": product.id,
                    "batch_id": batch.id,
                    "quantity": take,
                    "product_name_snapshot": product.name,
                    "selling_price_snapshot": item.selling_price,
                    "purchase_price_snapshot": float(batch.buying_price),
                    "batch_number_snapshot": batch.batch_number,
                    "expiry_date_snapshot": batch.expiry_date,
                }
                sale_items_snapshots.append(snapshot)

                self.stock_movement_repo.create({
                    "product_id": product.id,
                    "batch_id": batch.id,
                    "movement_type": MovementType.sale,
                    "quantity_change": -take,
                    "reference_type": "sale",
                    "reference_id": 0,
                    "created_by": user_id,
                    "notes": f"FIFO sale from batch {batch.batch_number}"
                }, user_id=user_id)

            if remaining_qty > 0:
                raise ValueError(f"Insufficient stock for product '{product.name}'. Needed {item.quantity}, available {item.quantity - remaining_qty}")

            total_amount += item.quantity * item.selling_price

        invoice_number = generate_invoice_number(self.sale_repo.db)
        sale = self.sale_repo.create({
            "invoice_number": invoice_number,
            "customer_name": sale_data.customer_name,
            "total_amount": total_amount,
            "sale_date": datetime.utcnow(),
            "invoice_status": InvoiceStatus.active,
            "created_by": user_id,
        }, user_id=user_id)

        for snap in sale_items_snapshots:
            self.sale_item_repo.create({
                "sale_id": sale.id,
                "batch_id": snap["batch_id"],
                "quantity": snap["quantity"],
                "product_name_snapshot": snap["product_name_snapshot"],
                "selling_price_snapshot": snap["selling_price_snapshot"],
                "purchase_price_snapshot": snap["purchase_price_snapshot"],
                "batch_number_snapshot": snap["batch_number_snapshot"],
                "expiry_date_snapshot": snap["expiry_date_snapshot"],
            })

        for movement in self.stock_movement_repo.db.query(self.stock_movement_repo.model).filter(
            self.stock_movement_repo.model.reference_type == "sale",
            self.stock_movement_repo.model.reference_id == 0,
            self.stock_movement_repo.model.created_by == user_id
        ).all():
            movement.reference_id = sale.id

        self.sale_repo.db.commit()
        self.sale_repo.db.refresh(sale)
        return sale

    # ========= NEW METHOD =========
    def cancel_sale(self, sale_id: int, user_id: int, reason: str = None):
        sale = self.sale_repo.get(sale_id)
        if not sale:
            raise ValueError("Sale not found")
        if sale.invoice_status != InvoiceStatus.active:
            raise ValueError("Only active sales can be cancelled")

        # Check for existing returns on any sale item
        for item in sale.items:
            if item.returns:
                raise ValueError("Cannot cancel a sale that has returns/refunds already")

        # Restock each item's batch
        for item in sale.items:
            batch = self.batch_repo.get(item.batch_id)
            if batch:
                batch.quantity_remaining += item.quantity
                # Record positive stock movement (cancellation restock)
                self.stock_movement_repo.create({
                    "product_id": batch.product_id,
                    "batch_id": batch.id,
                    "movement_type": MovementType.cancellation,
                    "quantity_change": item.quantity,
                    "reference_type": "sale_cancellation",
                    "reference_id": sale.id,
                    "created_by": user_id,
                    "notes": f"Cancelled invoice {sale.invoice_number}"
                }, user_id=user_id)

        # Update sale status
        sale.invoice_status = InvoiceStatus.cancelled
        sale.cancelled_at = datetime.utcnow()
        sale.cancelled_by = user_id
        sale.cancel_reason = reason
        self.sale_repo.db.commit()
        self.sale_repo.db.refresh(sale)
        return sale