from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from models.sale import Sale
from models.product import Product
from models.batch import Batch
from models.udhar import Udhar
from models.settings import Setting
from core.config import settings as app_settings

class DashboardService:
    def __init__(self, db: Session):
        self.db = db

    def get_stats(self):
        # 1. Today's sales count & revenue
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        today_sales = self.db.query(Sale).filter(
            Sale.sale_date >= today_start,
            Sale.invoice_status == "active"
        ).all()
        today_count = len(today_sales)
        today_revenue = sum(float(s.total_amount) for s in today_sales)

        # 2. Inventory items count (active products)
        product_count = self.db.query(Product).filter(Product.deleted_at == None).count()

        # 3. Expiring soon count (batches with quantity_remaining > 0 and expiry_date within alert days)
        alert_days = app_settings.EXPIRY_ALERT_DAYS
        setting_obj = self.db.query(Setting).filter(Setting.key == "expiry_alert_days").first()
        if setting_obj:
            try:
                alert_days = int(setting_obj.value)
            except:
                pass
        alert_date = datetime.utcnow() + timedelta(days=alert_days)
        expiring_batches = self.db.query(Batch).filter(
            Batch.quantity_remaining > 0,
            Batch.expiry_date <= alert_date,
            Batch.expiry_date >= datetime.utcnow()
        ).count()

        # 4. Pending udhar total
        pending_udhar = self.db.query(Udhar).filter(Udhar.status == "pending").all()
        pending_total = sum(float(u.remaining_amount) for u in pending_udhar)

        return {
            "today_sales_count": today_count,
            "today_revenue": round(today_revenue, 2),
            "total_products": product_count,
            "expiring_soon": expiring_batches,
            "pending_udhar_amount": round(pending_total, 2)
        }