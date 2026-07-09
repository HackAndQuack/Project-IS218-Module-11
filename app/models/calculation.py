# app/models/calculation.py

from datetime import datetime
import uuid
from typing import Optional, Union

from sqlalchemy import Column, String, DateTime, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pydantic import ValidationError

from app.database import Base
from app.operations.factory import CalculationFactory
from app.schemas.calculation import CalculationCreate

Number = Union[int, float]


class Calculation(Base):
    __tablename__ = 'calculations'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=True,
        index=True,
    )
    a = Column(Float, nullable=False)
    b = Column(Float, nullable=False)
    type = Column(String(20), nullable=False)
    result = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="calculations")

    def __repr__(self):
        return f"<Calculation(type={self.type}, a={self.a}, b={self.b}, result={self.result})>"

    @classmethod
    def create(
        cls,
        db,
        a: Number,
        b: Number,
        type: str,
        user_id: Optional[uuid.UUID] = None,
    ) -> "Calculation":
        """Validate, compute the result via the factory, and persist a new Calculation."""
        try:
            calc_create = CalculationCreate(a=a, b=b, type=type, user_id=user_id)
        except ValidationError as e:
            raise ValueError(str(e)) from e

        result = CalculationFactory.calculate(calc_create.type.value, calc_create.a, calc_create.b)

        new_calculation = cls(
            a=calc_create.a,
            b=calc_create.b,
            type=calc_create.type.value,
            result=result,
            user_id=calc_create.user_id,
        )

        db.add(new_calculation)
        db.flush()
        return new_calculation
