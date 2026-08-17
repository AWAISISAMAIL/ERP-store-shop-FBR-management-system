from sqlalchemy.orm import Session
from repositories.product_repo import ProductRepository
from repositories.batch_repo import BatchRepository
from repositories.stock_movement_repo import StockMovementRepository
from schemas.product import ProductCreate
from schemas.batch import BatchAdd
from datetime import datetime
from models.stock_movement import MovementType
import random

class ProductService:
    def __init__(self, db: Session):
        self.product_repo = ProductRepository(db)
        self.batch_repo = BatchRepository(db)
        self.stock_movement_repo = StockMovementRepository(db)

    def _generate_batch_number(self) -> str:
        """Auto-generate batch number: AUTO-YYYYMMDD-RRR (RRR=3-digit random)"""
        date_part = datetime.utcnow().strftime("%Y%m%d")
        random_part = str(random.randint(100, 999))
        return f"AUTO-{date_part}-{random_part}"

    def create_product_with_batch(self, data: ProductCreate, user_id: int):
        """Create a new product along with its first batch."""
        name = data.name.lower().strip()
        existing = self.product_repo.get_by_name(name)
        if existing:
            raise ValueError("Product with this name already exists")

        product = self.product_repo.create({
            "name": name,
            "category_id": data.category_id,
            "barcode": data.barcode,
            "pct_code": data.pct_code,
            "created_by": user_id
        }, user_id=user_id)

        batch_number = data.batch_number if data.batch_number else self._generate_batch_number()
        batch = self.batch_repo.create({
            "product_id": product.id,
            "batch_number": batch_number,
            "buying_price": data.buying_price,
            "quantity_remaining": data.quantity,
            "expiry_date": data.expiry_date,
            "received_date": datetime.utcnow(),
            "created_by": user_id
        }, user_id=user_id)

        self.stock_movement_repo.create({
            "product_id": product.id,
            "batch_id": batch.id,
            "movement_type": MovementType.purchase,
            "quantity_change": data.quantity,
            "reference_type": "purchase",
            "reference_id": product.id,
            "created_by": user_id,
            "notes": f"Initial batch: {batch_number}"
        }, user_id=user_id)

        return product, batch

    def add_batch_to_product(self, product_id: int, batch_data: BatchAdd, user_id: int):
        """Add a new batch to an existing product (restock)."""
        product = self.product_repo.get(product_id)
        if not product:
            raise ValueError("Product not found")

        batch_number = batch_data.batch_number if batch_data.batch_number else self._generate_batch_number()
        batch = self.batch_repo.create({
            "product_id": product.id,
            "batch_number": batch_number,
            "buying_price": batch_data.buying_price,
            "quantity_remaining": batch_data.quantity,
            "expiry_date": batch_data.expiry_date,
            "received_date": datetime.utcnow(),
            "created_by": user_id
        }, user_id=user_id)

        self.stock_movement_repo.create({
            "product_id": product.id,
            "batch_id": batch.id,
            "movement_type": MovementType.purchase,
            "quantity_change": batch_data.quantity,
            "reference_type": "restock",
            "reference_id": product.id,
            "created_by": user_id,
            "notes": f"Restock batch: {batch_number}"
        }, user_id=user_id)

        return batch