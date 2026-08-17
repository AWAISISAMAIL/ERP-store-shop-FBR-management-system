from sqlalchemy.orm import Session
from datetime import datetime
from repositories.salary_repo import SalaryRepository
from schemas.salary import SalaryCreate

class SalaryService:
    def __init__(self, db: Session):
        self.repo = SalaryRepository(db)

    def create(self, data: SalaryCreate, user_id: int):
        pay_date = data.payment_date if data.payment_date else datetime.utcnow()
        return self.repo.create({
            "employee_id": data.employee_id,
            "amount": data.amount,
            "payment_date": pay_date,
            "notes": data.notes,
            "created_by": user_id
        }, user_id=user_id)

    def list_all(self, skip: int = 0, limit: int = 100):
        return self.repo.get_multi(skip=skip, limit=limit, order_by=self.repo.model.payment_date.desc())