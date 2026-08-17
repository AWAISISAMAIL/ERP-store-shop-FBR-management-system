from sqlalchemy.orm import Session
from models.sale_item import SaleItem
from repositories.base import BaseRepository

class SaleItemRepository(BaseRepository[SaleItem]):
    def __init__(self, db: Session):
        super().__init__(SaleItem, db)