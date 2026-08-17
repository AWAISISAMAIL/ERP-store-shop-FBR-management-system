from sqlalchemy.orm import Session
from models.batch import Batch
from repositories.base import BaseRepository

class BatchRepository(BaseRepository[Batch]):
    def __init__(self, db: Session):
        super().__init__(Batch, db)

    def get_available_batches(self, product_id: int):
        """Get non‑empty, non‑expired batches for a product, ordered by received_date (FIFO)."""
        from datetime import datetime
        return self.db.query(Batch).filter(
            Batch.product_id == product_id,
            Batch.quantity_remaining > 0,
            Batch.expiry_date > datetime.utcnow()
        ).order_by(Batch.received_date.asc()).all()