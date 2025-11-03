from sqlalchemy import Column, Integer, DateTime, Boolean, Text, CheckConstraint, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base
from app.models.enums import TeamRole


class NvidiaEmployeeAssignment(Base):
    __tablename__ = "nvidia_employee_assignments"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey('nvidia_employees.id'), nullable=False)
    partner_id = Column(Integer, ForeignKey('partners.id'), nullable=True)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True)
    team_role = Column(Text, nullable=False)  # Stored as DB enum via migration; app uses string values from TeamRole

    is_active = Column(Boolean, nullable=False, default=True)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    assigned_by_employee_id = Column(Integer, ForeignKey('nvidia_employees.id'), nullable=True)
    responsibilities = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)

    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    employee = relationship('NvidiaEmployee', foreign_keys=[employee_id])
    assigned_by = relationship('NvidiaEmployee', foreign_keys=[assigned_by_employee_id])

    __table_args__ = (
        # Enforce exactly one of partner_id or customer_id is set
        CheckConstraint(
            "((partner_id IS NOT NULL)::int + (customer_id IS NOT NULL)::int) = 1",
            name='chk_exactly_one_target'
        ),
        # Partial unique indexes are created in Alembic
    )

    def __repr__(self):
        return f"<NvidiaEmployeeAssignment(id={self.id}, employee_id={self.employee_id}, team_role={self.team_role})>"


