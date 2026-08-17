from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from models.batch import Batch
from models.notification import Notification
from models.user import User
from models.settings import Setting
from core.config import settings

class NotificationService:
    def __init__(self, db: Session):
        self.db = db

    def create_expiry_notifications(self):
        """Check all batches and generate expiry alerts for owner."""
        owner = self.db.query(User).filter(
            User.role == "owner",
            User.deleted_at == None
        ).first()
        if not owner:
            return

        # Read alert days from settings, fallback to .env
        alert_days = settings.EXPIRY_ALERT_DAYS
        setting_obj = self.db.query(Setting).filter(Setting.key == "expiry_alert_days").first()
        if setting_obj:
            try:
                alert_days = int(setting_obj.value)
            except:
                pass

        now = datetime.utcnow()
        alert_date = now + timedelta(days=alert_days)
        high_alert_date = now + timedelta(days=1)

        batches = self.db.query(Batch).filter(Batch.quantity_remaining > 0).all()

        for batch in batches:
            product_name = batch.product.name if batch.product else "Unknown"
            if batch.expiry_date <= now:
                msg = f"EXPIRED: {product_name} (Batch {batch.batch_number}) expired on {batch.expiry_date.strftime('%Y-%m-%d')}"
                self._create(owner.id, msg, "expiry")
            elif batch.expiry_date <= high_alert_date:
                msg = f"HIGH PRIORITY: {product_name} (Batch {batch.batch_number}) expires on {batch.expiry_date.strftime('%Y-%m-%d')} (1 day left)"
                self._create(owner.id, msg, "expiry")
            elif batch.expiry_date <= alert_date:
                days_left = (batch.expiry_date - now).days
                msg = f"Warning: {product_name} (Batch {batch.batch_number}) expires on {batch.expiry_date.strftime('%Y-%m-%d')} ({days_left} days left)"
                self._create(owner.id, msg, "expiry")

    def _create(self, user_id: int, message: str, n_type: str):
        notif = Notification(
            user_id=user_id,
            message=message,
            type=n_type,
            is_read=False
        )
        self.db.add(notif)
        self.db.commit()

    def get_unread_count(self, user_id: int) -> int:
        return self.db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == False
        ).count()

    def list_notifications(self, user_id: int, skip: int = 0, limit: int = 50):
        return self.db.query(Notification).filter(
            Notification.user_id == user_id
        ).order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()

    def mark_as_read(self, notification_id: int, user_id: int):
        notif = self.db.query(Notification).filter(
            Notification.id == notification_id,
            Notification.user_id == user_id
        ).first()
        if notif and not notif.is_read:
            notif.is_read = True
            notif.read_at = datetime.utcnow()
            self.db.commit()
        return notif