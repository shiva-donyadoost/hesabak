from sqlalchemy import Column, Integer, String, ForeignKey
from app.core.database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    type = Column(String(10), nullable=False)  # income, expense
    icon = Column(String(50), nullable=True)
    color = Column(String(7), nullable=True)
