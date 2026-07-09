# ======================================================================================
# tests/integration/test_calculation.py
# ======================================================================================
# Purpose: Demonstrate Calculation model interactions (with its factory-computed result
#          and user_id foreign key) against a real database. Relies on 'conftest.py' for
#          database session management and test isolation.
# ======================================================================================

import pytest
import logging

from app.models.calculation import Calculation
from app.models.user import User
from tests.conftest import create_fake_calculation

logger = logging.getLogger(__name__)

# ======================================================================================
# Creation / Persistence Tests
# ======================================================================================

@pytest.mark.parametrize(
    "a, b, calc_type, expected_result",
    [
        (2, 3, "Add", 5),
        (5, 3, "Sub", 2),
        (4, 3, "Multiply", 12),
        (10, 2, "Divide", 5.0),
    ],
    ids=["add", "sub", "multiply", "divide"],
)
def test_create_calculation_stores_correct_data(db_session, a, b, calc_type, expected_result):
    """Insert a calculation of each type and confirm the DB stores the correct data."""
    calculation = Calculation.create(db_session, a=a, b=b, type=calc_type)
    db_session.commit()
    db_session.refresh(calculation)

    found = db_session.query(Calculation).filter_by(id=calculation.id).first()
    assert found is not None
    assert found.a == a
    assert found.b == b
    assert found.type == calc_type
    assert found.result == expected_result
    logger.info(f"Successfully created and verified calculation {found.id}")


def test_create_calculation_with_faker(db_session):
    calc_data = create_fake_calculation()
    calculation = Calculation.create(db_session, **calc_data)
    db_session.commit()
    db_session.refresh(calculation)

    assert calculation.id is not None
    assert calculation.result is not None


def test_test_calculation_fixture_is_persisted_and_owned(db_session, test_calculation, test_user):
    found = db_session.query(Calculation).filter_by(id=test_calculation.id).first()
    assert found is not None
    assert found.user_id == test_user.id

# ======================================================================================
# Foreign Key / Relationship Tests
# ======================================================================================

def test_calculation_belongs_to_user(db_session, test_user):
    calculation = Calculation.create(db_session, a=1, b=2, type="Add", user_id=test_user.id)
    db_session.commit()
    db_session.refresh(calculation)

    assert calculation.user_id == test_user.id
    assert calculation.user.id == test_user.id
    assert calculation in test_user.calculations


def test_calculation_user_id_optional(db_session):
    """A calculation can be created without a user_id (no auth-protected routes yet)."""
    calculation = Calculation.create(db_session, a=1, b=2, type="Add")
    db_session.commit()
    db_session.refresh(calculation)

    assert calculation.user_id is None


def test_deleting_user_cascades_to_calculations(db_session, test_user):
    calculation = Calculation.create(db_session, a=1, b=2, type="Add", user_id=test_user.id)
    db_session.commit()
    calc_id = calculation.id

    db_session.delete(test_user)
    db_session.commit()

    found = db_session.query(Calculation).filter_by(id=calc_id).first()
    assert found is None

# ======================================================================================
# Error Case Tests
# ======================================================================================

def test_create_calculation_invalid_type_not_persisted(db_session):
    """An invalid type should raise before any row is inserted."""
    initial_count = db_session.query(Calculation).count()

    with pytest.raises(ValueError, match="Type must be one of"):
        Calculation.create(db_session, a=1, b=2, type="Modulo")

    final_count = db_session.query(Calculation).count()
    assert final_count == initial_count


def test_create_calculation_divide_by_zero_not_persisted(db_session):
    """Dividing by zero should raise before any row is inserted."""
    initial_count = db_session.query(Calculation).count()

    with pytest.raises(ValueError, match="Cannot divide by zero"):
        Calculation.create(db_session, a=10, b=0, type="Divide")

    final_count = db_session.query(Calculation).count()
    assert final_count == initial_count


def test_calculation_persistence_after_failed_creation(db_session):
    """A valid calculation should remain intact after a subsequent failed creation attempt."""
    valid = Calculation.create(db_session, a=1, b=1, type="Add")
    db_session.commit()
    valid_id = valid.id

    with pytest.raises(ValueError):
        Calculation.create(db_session, a=1, b=0, type="Divide")

    found = db_session.query(Calculation).filter_by(id=valid_id).first()
    assert found is not None
    assert found.result == 2
