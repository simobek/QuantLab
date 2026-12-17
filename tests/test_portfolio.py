import pytest

from quantlab.portfolio import Portfolio


@pytest.fixture
def portfolio():
    return Portfolio(10000)


def test_initial_state(portfolio):
    assert portfolio.cash == 10000
    assert portfolio.quantity == 0
    assert portfolio.average_cost == 0
    assert portfolio.realized_pnl == 0
    assert portfolio.total_fees == 0


def test_buy_with_fee(portfolio):
    portfolio.buy(20, 100, fee=10)

    assert portfolio.cash == pytest.approx(7990)
    assert portfolio.quantity == 20
    assert portfolio.average_cost == pytest.approx(100.5)
    assert portfolio.total_fees == pytest.approx(10)
    assert portfolio.realized_pnl == 0


def test_weighted_average(portfolio):
    portfolio.buy(10, 100)
    portfolio.buy(20, 130)

    assert portfolio.quantity == 30
    assert portfolio.average_cost == pytest.approx(120)
    assert portfolio.cash == pytest.approx(6400)
    assert portfolio.realized_pnl == 0


def test_partial_sell(portfolio):
    portfolio.buy(20, 100, fee=10)
    portfolio.sell(5, 120, fee=5)

    assert portfolio.quantity == 15
    assert portfolio.cash == pytest.approx(8585)
    assert portfolio.average_cost == pytest.approx(100.5)
    assert portfolio.realized_pnl == pytest.approx(92.5)
    assert portfolio.total_fees == pytest.approx(15)


def test_full_liquidation(portfolio):
    portfolio.buy(20, 100, fee=10)
    portfolio.sell(20, 120, fee=5)

    assert portfolio.quantity == 0
    assert portfolio.average_cost == 0
    assert portfolio.cash == pytest.approx(10385)
    assert portfolio.realized_pnl == pytest.approx(385)
    assert portfolio.total_fees == pytest.approx(15)
    assert portfolio.unrealized_pnl(120) == 0
    assert portfolio.market_value(120) == 0


def test_realized_loss(portfolio):
    portfolio.buy(10, 100)
    portfolio.sell(5, 80)

    assert portfolio.realized_pnl == pytest.approx(-100)
    assert portfolio.quantity == 5
    assert portfolio.average_cost == pytest.approx(100)
    assert portfolio.cash == pytest.approx(9400)


def test_round_trip_fees(portfolio):
    portfolio.buy(10, 100, fee=10)
    portfolio.sell(10, 100, fee=5)

    assert portfolio.quantity == 0
    assert portfolio.average_cost == 0
    assert portfolio.total_fees == pytest.approx(15)
    assert portfolio.realized_pnl == pytest.approx(-15)
    assert portfolio.cash == pytest.approx(9985)

    assert portfolio.realized_pnl == pytest.approx(
        -portfolio.total_fees
    )


def test_insufficient_shares(portfolio):
    portfolio.buy(10, 100)

    with pytest.raises(ValueError):
        portfolio.sell(11, 100)


def test_insufficient_cash(portfolio):
    previous_state = vars(portfolio).copy()

    with pytest.raises(ValueError):
        portfolio.buy(100, 100, fee=10)

    assert vars(portfolio) == previous_state


@pytest.mark.parametrize("side", ["buy", "sell"])
@pytest.mark.parametrize("quantity", [0, -1, 1.5, True, False])
def test_invalid_quantity(portfolio, side, quantity):
    portfolio.buy(10, 100)

    previous_state = vars(portfolio).copy()

    with pytest.raises(ValueError):
        getattr(portfolio, side)(quantity, 100)

    assert vars(portfolio) == previous_state


@pytest.mark.parametrize("side", ["buy", "sell"])
@pytest.mark.parametrize(
    "price",
    [0, -100, float("nan"), float("inf"), float("-inf")]
)
def test_invalid_price(portfolio, side, price):
    portfolio.buy(10, 100)

    previous_state = vars(portfolio).copy()

    with pytest.raises(ValueError):
        getattr(portfolio, side)(1, price)

    assert vars(portfolio) == previous_state


@pytest.mark.parametrize("side", ["buy", "sell"])
@pytest.mark.parametrize(
    "fee",
    [-1, float("nan"), float("inf"), float("-inf")]
)
def test_invalid_fee(portfolio, side, fee):
    portfolio.buy(10, 100)

    previous_state = vars(portfolio).copy()

    with pytest.raises(ValueError):
        getattr(portfolio, side)(1, 100, fee=fee)

    assert vars(portfolio) == previous_state


def test_rejected_sell_preserves_state():
    portfolio = Portfolio(105)
    portfolio.buy(10, 10)

    previous_state = vars(portfolio).copy()

    # Cash = 5
    # Gross proceeds = 20
    # Net proceeds = 20 - 30 = -10
    # Resulting cash = -5

    with pytest.raises(ValueError):
        portfolio.sell(2, 10, fee=30)

    assert vars(portfolio) == previous_state


def test_accounting_invariant(portfolio):

    def check_invariant(market_price):
        assert portfolio.equity(market_price) == pytest.approx(
            portfolio.initial_cash
            + portfolio.realized_pnl
            + portfolio.unrealized_pnl(market_price)
        )

    check_invariant(100)

    portfolio.buy(10, 100, fee=5)
    check_invariant(100)

    portfolio.buy(20, 120, fee=10)
    check_invariant(120)

    portfolio.sell(5, 150, fee=3)
    check_invariant(150)

    portfolio.sell(10, 80, fee=5)
    check_invariant(80)

    portfolio.buy(5, 90, fee=2)
    check_invariant(90)

    portfolio.sell(20, 110, fee=8)
    check_invariant(110)

    assert portfolio.quantity == 0
    assert portfolio.average_cost == 0


@pytest.mark.parametrize(
    "initial_cash",
    [-1, float("nan"), float("inf"), float("-inf")]
)
def test_invalid_initial_cash(initial_cash):
    with pytest.raises(ValueError):
        Portfolio(initial_cash)