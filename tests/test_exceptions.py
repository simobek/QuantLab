import pytest
from quantlab.exceptions import FinancialRejection, InsufficientCashError, InsufficientPositionError

@pytest.mark.parametrize("kind", [FinancialRejection, InsufficientCashError, InsufficientPositionError])
def test_hierarchy_and_message(kind):
    error = kind("requested 20, available 10")
    assert isinstance(error, ValueError)
    assert isinstance(error, FinancialRejection)
    assert str(error) == "requested 20, available 10"
    with pytest.raises(FinancialRejection):
        raise error

def test_ordinary_value_error():
    assert not isinstance(ValueError("invalid"), FinancialRejection)


def test_new_base_name_and_compatibility():
    from quantlab.exceptions import OrderRejectedError
    assert FinancialRejection is OrderRejectedError
    assert issubclass(InsufficientCashError,OrderRejectedError)
    assert issubclass(InsufficientPositionError,OrderRejectedError)
