from sqlalchemy.orm import Session
from datetime import datetime
from repositories.expense_repo import ExpenseRepository
from schemas.expense import ExpenseCreate

class ExpenseService:
    def __init__(self, db: Session):
        self.repo = ExpenseRepository(db)

    def create(self, data: ExpenseCreate, user_id: int):
        expense_date = data.date if data.date else datetime.utcnow()   # <-- Auto if not given
        return self.repo.create({
            "category": data.category,
            "amount": data.amount,
            "date": expense_date,
            "description": data.description,
            "created_by": user_id
        }, user_id=user_id)

    def list_all(self, skip: int = 0, limit: int = 100):
        return self.repo.get_multi(skip=skip, limit=limit, order_by=self.repo.model.date.desc())