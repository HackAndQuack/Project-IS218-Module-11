# app/operations/factory.py

"""
Module: factory.py

Factory Pattern for Calculation Operations.

CalculationFactory centralizes the mapping from a calculation "type" string
(Add/Sub/Multiply/Divide) to the arithmetic function that implements it,
reusing the existing tested functions in app.operations instead of
duplicating arithmetic logic.
"""

from app.operations import Number, add, subtract, multiply, divide


class CalculationFactory:
    """Factory that resolves a calculation type to the correct operation."""

    _OPERATIONS = {
        "add": add,
        "sub": subtract,
        "multiply": multiply,
        "divide": divide,
    }

    @classmethod
    def calculate(cls, type: str, a: Number, b: Number) -> Number:
        """
        Compute the result of a calculation for the given type.

        Parameters:
        - type (str): The calculation type (case-insensitive: Add, Sub, Multiply, Divide).
        - a (int or float): The first operand.
        - b (int or float): The second operand.

        Returns:
        - int or float: The result of applying the operation to a and b.

        Raises:
        - ValueError: If the type is not one of the supported operations,
          or if the operation itself is invalid (e.g. dividing by zero).
        """
        operation = cls._OPERATIONS.get(type.strip().lower())
        if operation is None:
            raise ValueError(f"Unsupported calculation type: {type}")
        return operation(a, b)
