from sqlalchemy.orm import Session
from models.category import Category
from repositories.base import BaseRepository

class CategoryRepository(BaseRepository[Category]):
    def __init__(self, db: Session):
        super().__init__(Category, db)

    def get_by_name(self, name: str):
        """Find category by normalized name."""
        return self.db.query(Category).filter(
            Category.name == name.lower().strip(),
            Category.deleted_at == None
        ).first()