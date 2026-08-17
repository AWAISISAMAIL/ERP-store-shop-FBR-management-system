from sqlalchemy.orm import Session
from models.product import Product
from repositories.base import BaseRepository

class ProductRepository(BaseRepository[Product]):
    def __init__(self, db: Session):
        super().__init__(Product, db)

    def get_by_name(self, name: str):
        """Find product by normalized name (lowercase, trim)."""
        return self.db.query(Product).filter(
            Product.name == name.lower().strip(),
            Product.deleted_at == None
        ).first()