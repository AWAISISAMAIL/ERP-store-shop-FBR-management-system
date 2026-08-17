from sqlalchemy.orm import Session
from models.expense import Expense
from repositories.base import BaseRepository

class ExpenseRepository(BaseRepository[Expense]):
    def __init__(self, db: Session):
        super().__init__(Expense, db)