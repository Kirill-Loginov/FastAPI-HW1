# app/models.py
from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey, Float
from sqlalchemy.orm import relationship

from database import Base

class Advertisement(Base):
    __tablename__ = "advertisements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(50), nullable=False)
    description = Column(String(200), nullable=False)
    price = Column(Float, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    time_of_create = Column(DateTime(timezone=True), server_default=func.now())

    # Связь с моделью User
    author = relationship("User", back_populates="ads")

    def to_dict(self):
        """Вспомогательный метод для преобразования ORM-объекта в словарь."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "price": self.price,
            "user_id": self.user_id,
            "author_name": self.author.name if self.author else None,
            "time_of_create": self.time_of_create.isoformat() if self.time_of_create else None,
        }

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String(30), nullable=False)
    password = Column(String(50), nullable=False)
    registration_time = Column(DateTime, server_default=func.now(),)
    # Связь с моделью Advertisement
    ads = relationship("Advertisement", back_populates="author")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "registration_time": str(self.registration_time) if self.registration_time else None,
        }