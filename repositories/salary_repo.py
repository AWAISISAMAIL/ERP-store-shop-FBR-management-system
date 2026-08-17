from sqlalchemy.orm import Session
from models.salary import Salary
from repositories.base import BaseRepository

class SalaryRepository(BaseRepository[Salary]):
    def __init__(self, db: Session):
        super().__init__(Salary, db)