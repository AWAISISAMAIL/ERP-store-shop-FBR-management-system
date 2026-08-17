from sqlalchemy.orm import Session
from repositories.category_repo import CategoryRepository
from models.category import Category

class CategoryService:
    def __init__(self, db: Session):
        self.repo = CategoryRepository(db)

    def get_all(self, skip: int = 0, limit: int = 100):
        return self.repo.get_multi(skip=skip, limit=limit, order_by=Category.name)

    def get_by_id(self, category_id: int):
        cat = self.repo.get(category_id)
        if not cat:
            raise ValueError("Category not found")
        return cat

    def create(self, name: str, description: str = "", user_id: int = None):
        name = name.lower().strip()
        existing = self.repo.get_by_name(name)
        if existing:
            raise ValueError("Category with this name already exists")
        return self.repo.create({"name": name, "description": description}, user_id=user_id)

    def update(self, category_id: int, name: str = None, description: str = None, user_id: int = None):
        cat = self.get_by_id(category_id)
        if name:
            name = name.lower().strip()
            if name != cat.name and self.repo.get_by_name(name):
                raise ValueError("Category with this name already exists")
            cat.name = name
        if description is not None:
            cat.description = description
        if user_id:
            cat.updated_by = user_id
        self.repo.db.commit()
        self.repo.db.refresh(cat)
        return cat

    def delete(self, category_id: int, user_id: int = None, reason: str = ""):
        return self.repo.soft_delete(category_id, user_id, reason)