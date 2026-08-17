from sqlalchemy.orm import Session
from models.sale import Sale
from repositories.base import BaseRepository

class SaleRepository(BaseRepository[Sale]):
    def __init__(self, db: Session):
        super().__init__(Sale, db)