# app/schemas/calculation.py

from enum import Enum
from typing import Optional
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator


class CalculationType(str, Enum):
    """Supported calculation types."""
    ADD = "Add"
    SUB = "Sub"
    MULTIPLY = "Multiply"
    DIVIDE = "Divide"


class CalculationBase(BaseModel):
    """Base schema with the fields shared by all calculation requests."""
    a: float = Field(example=10.5)
    b: float = Field(example=2)
    type: CalculationType = Field(example="Add")

    model_config = ConfigDict(from_attributes=True)

    @field_validator("type", mode="before")
    @classmethod
    def normalize_type(cls, value):
        """Accept any casing (e.g. 'add', 'ADD', 'Add') and map it to the canonical enum value."""
        if isinstance(value, CalculationType):
            return value
        if isinstance(value, str):
            for member in CalculationType:
                if value.strip().lower() == member.value.lower():
                    return member
        raise ValueError(
            f"Type must be one of: {', '.join(m.value for m in CalculationType)}"
        )

    @model_validator(mode="after")
    def validate_divisor(self) -> "CalculationBase":
        """Reject division by zero before it ever reaches the factory/DB."""
        if self.type == CalculationType.DIVIDE and self.b == 0:
            raise ValueError("Cannot divide by zero")
        return self


class CalculationCreate(CalculationBase):
    """Schema for creating a new Calculation."""
    user_id: Optional[UUID] = Field(default=None, example="123e4567-e89b-12d3-a456-426614174000")


class CalculationRead(CalculationBase):
    """Schema for returning a Calculation (omits nothing sensitive; calculations have no PII)."""
    id: UUID
    user_id: Optional[UUID] = None
    result: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
