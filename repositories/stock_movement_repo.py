from sqlalchemy.orm import Session
from models.stock_movement import StockMovement
from repositories.base import BaseRepository

class StockMovementRepository(BaseRepository[StockMovement]):
    def __init__(self, db: Session):
        super().__init__(StockMovement, db)