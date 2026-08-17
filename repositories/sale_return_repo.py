from sqlalchemy.orm import Session
from models.sale_return import SaleReturn
from repositories.base import BaseRepository

class SaleReturnRepository(BaseRepository[SaleReturn]):
    def __init__(self, db: Session):
        super().__init__(SaleReturn, db)