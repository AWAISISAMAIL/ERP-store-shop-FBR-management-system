from sqlalchemy.orm import Session
from datetime import datetime
from models.batch import Batch
from models.expired_product import ExpiredProduct
from models.product import Product
from repositories.stock_movement_repo import StockMovementRepository
from models.stock_movement import MovementType

class ExpiredService:
    def __init__(self, db: Session):
        self.db = db
        self.stock_movement_repo = StockMovementRepository(db)

    def remove_expired_batch(self, batch_id: int, user_id: int, reason: str = None):
        batch = self.db.query(Batch).filter(Batch.id == batch_id).first()
        if not batch:
            raise ValueError("Batch not found")
        if batch.quantity_remaining <= 0:
            raise ValueError("Batch already empty")

        product = self.db.query(Product).filter(Product.id == batch.product_id).first()
        if not product:
            raise ValueError("Product not found for batch")

        # Create expired product record
        expired_entry = ExpiredProduct(
            batch_id=batch.id,
            product_id=product.id,
            expiry_date=batch.expiry_date,
            quantity_expired=batch.quantity_remaining,
            removed_by=user_id,
            removed_date=datetime.utcnow(),
            reason=reason,
            created_by=user_id
        )
        self.db.add(expired_entry)

        # Record stock movement
        self.stock_movement_repo.create({
            "product_id": product.id,
            "batch_id": batch.id,
            "movement_type": MovementType.expired,
            "quantity_change": -batch.quantity_remaining,
            "reference_type": "expiry_removal",
            "reference_id": batch.id,
            "created_by": user_id,
            "notes": reason or "Expired batch removed"
        }, user_id=user_id)

        # Zero out batch
        batch.quantity_remaining = 0
        self.db.commit()
        return expired_entry