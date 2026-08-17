from typing import TypeVar, Generic, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime

ModelType = TypeVar("ModelType")

class BaseRepository(Generic[ModelType]):
    def __init__(self, model: ModelType, db: Session):
        self.model = model
        self.db = db

    def get(self, id: int) -> Optional[ModelType]:
        """Get a record by primary key (ignoring soft‑deleted if SoftDeleteMixin)."""
        return self.db.query(self.model).filter(
            self.model.id == id
        ).first()

    def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        order_by=None,
        **filters
    ) -> List[ModelType]:
        """Get multiple records with pagination and optional filters."""
        query = self.db.query(self.model)
        if hasattr(self.model, 'deleted_at'):
            query = query.filter(self.model.deleted_at == None)
        for key, value in filters.items():
            if value is not None:
                query = query.filter(getattr(self.model, key) == value)
        if order_by is not None:
            query = query.order_by(order_by)
        return query.offset(skip).limit(limit).all()

    def create(self, data: dict, user_id: Optional[int] = None) -> ModelType:
        """Create a record, optionally setting audit fields."""
        obj = self.model(**data)
        if user_id and hasattr(self.model, 'created_by'):
            obj.created_by = user_id
            obj.updated_by = user_id
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, id: int, data: dict, user_id: Optional[int] = None) -> Optional[ModelType]:
        """Update a record and set audit fields."""
        obj = self.get(id)
        if not obj:
            return None
        for key, value in data.items():
            setattr(obj, key, value)
        if user_id and hasattr(self.model, 'updated_by'):
            obj.updated_by = user_id
        if hasattr(self.model, 'updated_at'):
            obj.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def soft_delete(self, id: int, user_id: Optional[int] = None, reason: Optional[str] = None) -> Optional[ModelType]:
        """Soft‑delete a record (sets deleted_at)."""
        obj = self.get(id)
        if not obj:
            return None
        if hasattr(self.model, 'deleted_at'):
            obj.deleted_at = datetime.utcnow()
        if user_id and hasattr(self.model, 'deleted_by'):
            obj.deleted_by = user_id
        if reason and hasattr(self.model, 'delete_reason'):
            obj.delete_reason = reason
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def count(self, **filters) -> int:
        """Count records with optional filters."""
        query = self.db.query(func.count(self.model.id))
        if hasattr(self.model, 'deleted_at'):
            query = query.filter(self.model.deleted_at == None)
        for key, value in filters.items():
            if value is not None:
                query = query.filter(getattr(self.model, key) == value)
        return query.scalar()