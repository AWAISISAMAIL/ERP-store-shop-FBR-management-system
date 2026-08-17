from sqlalchemy.orm import Session
from datetime import datetime
from repositories.udhar_repo import UdharRepository
from schemas.udhar import UdharCreate, UdharPaymentCreate
from models.udhar import Udhar, UdharPayment, UdharStatus

class UdharService:
    def __init__(self, db: Session):
        self.repo = UdharRepository(db)

    def create(self, data: UdharCreate, user_id: int):
        udhar_date = data.date if data.date else datetime.utcnow()
        return self.repo.create({
            "customer_name": data.customer_name,
            "amount": data.amount,
            "remaining_amount": data.amount,    # initially same as amount
            "date": udhar_date,
            "notes": data.notes,
            "sale_id": data.sale_id,
            "status": UdharStatus.pending,
            "created_by": user_id
        }, user_id=user_id)

    def list_all(self, skip: int = 0, limit: int = 100, status: str = None):
        filters = {}
        if status:
            filters["status"] = status
        return self.repo.get_multi(skip=skip, limit=limit, order_by=self.repo.model.date.desc(), **filters)

    def get_by_id(self, udhar_id: int):
        udhar = self.repo.get(udhar_id)
        if not udhar:
            raise ValueError("Udhar record not found")
        return udhar

    def add_payment(self, udhar_id: int, payment_data: UdharPaymentCreate, user_id: int):
        udhar = self.get_by_id(udhar_id)
        if udhar.status == UdharStatus.paid:
            raise ValueError("Udhar already fully paid")

        # Validate payment amount
        if payment_data.amount <= 0:
            raise ValueError("Payment amount must be positive")
        if payment_data.amount > udhar.remaining_amount:
            raise ValueError(f"Payment exceeds remaining amount ({udhar.remaining_amount:.2f})")

        # Create payment record
        pay_date = payment_data.payment_date if payment_data.payment_date else datetime.utcnow()
        payment = UdharPayment(
            udhar_id=udhar_id,
            amount=payment_data.amount,
            payment_date=pay_date,
            notes=payment_data.notes,
            created_by=user_id
        )
        self.repo.db.add(payment)

        # Update udhar remaining
        udhar.remaining_amount -= payment_data.amount
        if udhar.remaining_amount <= 0:
            udhar.remaining_amount = 0
            udhar.status = UdharStatus.paid
            udhar.paid_date = pay_date

        self.repo.db.commit()
        self.repo.db.refresh(udhar)
        return udhar

    def mark_as_paid(self, udhar_id: int, paid_date: datetime = None, user_id: int = None):
        """Mark entire udhar as paid instantly (full payment shortcut)."""
        udhar = self.get_by_id(udhar_id)
        if udhar.status == UdharStatus.paid:
            raise ValueError("Udhar already paid")
        pay_date = paid_date if paid_date else datetime.utcnow()

        # Create a payment for the full remaining amount
        payment = UdharPayment(
            udhar_id=udhar_id,
            amount=udhar.remaining_amount,
            payment_date=pay_date,
            notes="Full payment (shortcut)",
            created_by=user_id
        )
        self.repo.db.add(payment)

        udhar.remaining_amount = 0
        udhar.status = UdharStatus.paid
        udhar.paid_date = pay_date
        self.repo.db.commit()
        self.repo.db.refresh(udhar)
        return udhar