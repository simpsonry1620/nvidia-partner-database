from sqlalchemy import Column, Integer, String, DateTime, Boolean, Index
from sqlalchemy.sql import func
from app.db.database import Base


class NvidiaEmployee(Base):
    __tablename__ = "nvidia_employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    title = Column(String(255), nullable=True)
    organization = Column(String(255), nullable=True)

    # Metadata
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now(), onupdate=func.now(), nullable=False)

    __table_args__ = (
        Index('ix_nvidia_employees_active', 'is_active'),
        # Functional index created via Alembic for LOWER(name)
    )

    def __repr__(self):
        return f"<NvidiaEmployee(id={self.id}, name='{self.name}')>"


