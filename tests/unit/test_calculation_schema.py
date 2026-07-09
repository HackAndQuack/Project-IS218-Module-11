# tests/unit/test_calculation_schema.py

import pytest
from uuid import uuid4
from datetime import datetime
from pydantic import ValidationError

from app.schemas.calculation import CalculationType, CalculationCreate, CalculationRead


@pytest.mark.parametrize(
    "calc_type",
    ["Add", "Sub", "Multiply", "Divide", "add", "MULTIPLY"],
)
def test_calculation_create_valid(calc_type):
    """CalculationCreate should accept valid data for every supported type,
    regardless of the input casing, and normalize it to the canonical enum value."""
    data = {"a": 10, "b": 2, "type": calc_type}
    calc = CalculationCreate(**data)
    assert calc.a == 10
    assert calc.b == 2
    assert calc.type in CalculationType


def test_calculation_create_optional_user_id_defaults_none():
    calc = CalculationCreate(a=1, b=2, type="Add")
    assert calc.user_id is None


def test_calculation_create_with_user_id():
    user_id = uuid4()
    calc = CalculationCreate(a=1, b=2, type="Add", user_id=user_id)
    assert calc.user_id == user_id


def test_calculation_create_invalid_type():
    with pytest.raises(ValidationError, match="Type must be one of"):
        CalculationCreate(a=1, b=2, type="Modulo")


def test_calculation_create_divide_by_zero_rejected():
    with pytest.raises(ValidationError, match="Cannot divide by zero"):
        CalculationCreate(a=10, b=0, type="Divide")


def test_calculation_create_divide_nonzero_allowed():
    calc = CalculationCreate(a=10, b=2, type="Divide")
    assert calc.type == CalculationType.DIVIDE


@pytest.mark.parametrize("missing_field", ["a", "b", "type"])
def test_calculation_create_missing_required_field(missing_field):
    data = {"a": 1, "b": 2, "type": "Add"}
    del data[missing_field]
    with pytest.raises(ValidationError):
        CalculationCreate(**data)


def test_calculation_read_from_attributes():
    """CalculationRead should populate correctly from an ORM-like object (from_attributes)."""

    class FakeORMCalculation:
        id = uuid4()
        user_id = uuid4()
        a = 4
        b = 2
        type = "Divide"
        result = 2.0
        created_at = datetime.utcnow()
        updated_at = datetime.utcnow()

    calc = CalculationRead.model_validate(FakeORMCalculation())
    assert calc.type == CalculationType.DIVIDE
    assert calc.result == 2.0
