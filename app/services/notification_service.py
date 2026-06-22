from sqlalchemy.orm import Session
from app.models.notification import Notification


def get_unread_count(user_id: int, db: Session) -> int:
    return db.query(Notification).filter(
        Notification.user_id == user_id,
        Notification.is_read == False,
    ).count()


def get_notifications(user_id: int, db: Session, limit: int = 50):
    return db.query(Notification).filter(
        Notification.user_id == user_id,
    ).order_by(Notification.created_at.desc()).limit(limit).all()


def mark_as_read(notification_id: int, user_id: int, db: Session):
    n = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == user_id,
    ).first()
    if n:
        n.is_read = True
        db.commit()


def create_notification(user_id: int, title: str, message: str, db: Session):
    n = Notification(user_id=user_id, title=title, message=message)
    db.add(n)
    db.commit()
