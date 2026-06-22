from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from app.core.database import Base


class RecurringTransaction(Base):
    __tablename__ = "recurring_transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    amount = Column(Float, nullable=False)
    type = Column(String(10), nullable=False)  # income, expense
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    frequency = Column(String(20), nullable=False)  # daily, weekly, monthly, yearly
    next_run = Column(DateTime, nullable=False)
    active = Column(Boolean, default=True)
