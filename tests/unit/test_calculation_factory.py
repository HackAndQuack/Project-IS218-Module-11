# tests/unit/test_calculation_factory.py

import pytest
from app.operations.factory import CalculationFactory


@pytest.mark.parametrize(
    "calc_type, a, b, expected",
    [
        ("Add", 2, 3, 5),
        ("add", 2, 3, 5),
        ("ADD", 2, 3, 5),
        ("Sub", 5, 3, 2),
        ("Multiply", 4, 3, 12),
        ("Divide", 10, 2, 5.0),
    ],
    ids=[
        "add_canonical_case",
        "add_lowercase",
        "add_uppercase",
        "subtract",
        "multiply",
        "divide",
    ],
)
def test_calculate_selects_correct_operation(calc_type, a, b, expected):
    """CalculationFactory.calculate should dispatch to the correct arithmetic
    function regardless of the casing of the type string."""
    assert CalculationFactory.calculate(calc_type, a, b) == expected


def test_calculate_unsupported_type_raises():
    with pytest.raises(ValueError, match="Unsupported calculation type"):
        CalculationFactory.calculate("Modulo", 5, 2)


def test_calculate_divide_by_zero_raises():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        CalculationFactory.calculate("Divide", 5, 0)
