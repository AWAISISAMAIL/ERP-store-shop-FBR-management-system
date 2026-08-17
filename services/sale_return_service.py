from sqlalchemy.orm import Session
from datetime import datetime
from repositories.sale_return_repo import SaleReturnRepository
from repositories.sale_item_repo import SaleItemRepository
from repositories.batch_repo import BatchRepository
from repositories.stock_movement_repo import StockMovementRepository
from schemas.sale_return import SaleReturnCreate
from models.stock_movement import MovementType

class SaleReturnService:
    def __init__(self, db: Session):
        self.return_repo = SaleReturnRepository(db)
        self.sale_item_repo = SaleItemRepository(db)
        self.batch_repo = BatchRepository(db)
        self.stock_movement_repo = StockMovementRepository(db)

    def process_return(self, return_data: SaleReturnCreate, user_id: int):
        """Process a return, exchange, or correction."""
        # Validate sale item
        sale_item = self.sale_item_repo.get(return_data.sale_item_id)
        if not sale_item:
            raise ValueError("Sale item not found")

        # Calculate total already returned for this item (no soft‑delete filter needed)
        existing_returns = self.return_repo.db.query(self.return_repo.model).filter(
            self.return_repo.model.sale_item_id == return_data.sale_item_id
        ).all()
        total_returned = sum(r.quantity_returned for r in existing_returns)

        if return_data.quantity_returned > (sale_item.quantity - total_returned):
            raise ValueError(f"Cannot return more than remaining quantity ({sale_item.quantity - total_returned})")

        # Create the return record
        new_return = self.return_repo.create({
            "sale_item_id": return_data.sale_item_id,
            "adjustment_type": return_data.adjustment_type,
            "quantity_returned": return_data.quantity_returned,
            "reason": return_data.reason,
            "refund_amount": return_data.refund_amount,
            "returned_by": user_id,
            "return_date": datetime.utcnow(),
            "created_by": user_id
        }, user_id=user_id)

        # For 'return' and 'exchange', restock the batch
        if return_data.adjustment_type in ["return", "exchange"]:
            batch = self.batch_repo.get(sale_item.batch_id)
            if batch:
                batch.quantity_remaining += return_data.quantity_returned
                # Record stock movement
                self.stock_movement_repo.create({
                    "product_id": batch.product_id,
                    "batch_id": batch.id,
                    "movement_type": MovementType.return_item,
                    "quantity_change": return_data.quantity_returned,
                    "reference_type": "sale_return",
                    "reference_id": new_return.id,
                    "created_by": user_id,
                    "notes": f"Return from sale item {sale_item.id}"
                }, user_id=user_id)
                self.batch_repo.db.commit()

        # 'correction' doesn't affect stock, just a record
        return new_return