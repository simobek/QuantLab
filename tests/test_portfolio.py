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

@pytest.mark.parametrize("method", ["market_value", "equity", "unrealized_pnl"])
@pytest.mark.parametrize("price", [0, -1, True, False, "100", None, float("nan"), float("inf"), float("-inf"), 10**1000])
def test_invalid_valuation_prices(portfolio, method, price):
    with pytest.raises(ValueError):
        getattr(portfolio, method)(price)


@pytest.mark.parametrize("cash", [True, False, "100", None, 10**1000])
def test_invalid_cash_types(cash):
    with pytest.raises(ValueError):
        Portfolio(cash)


def test_zero_capital():
    p = Portfolio(0)
    assert p.equity(100) == 0
    with pytest.raises(ValueError):
        p.buy(1, 100)


def test_exact_cash_including_fee():
    p = Portfolio(105)
    p.buy(10, 10, fee=5)
    assert p.cash == pytest.approx(0)
    assert p.average_cost == pytest.approx(10.5)


def test_reopening_position():
    p = Portfolio(1000)
    p.buy(5, 100, fee=5)
    p.sell(5, 110, fee=2)
    p.buy(2, 80, fee=4)
    assert p.average_cost == pytest.approx(82)
    assert p.realized_pnl == pytest.approx(43)
    assert p.total_fees == pytest.approx(11)
    assert p.equity(90) == pytest.approx(p.initial_cash + p.realized_pnl + p.unrealized_pnl(90))


@pytest.mark.parametrize("side", ["buy", "sell"])
@pytest.mark.parametrize("field,value", [("quantity", type("IntChild", (int,), {})(1)), ("quantity", 10**1000), ("price", True), ("price", "10"), ("fee", False), ("fee", "1"), ("fee", 10**1000)])
def test_rejected_input_preserves_state(portfolio, side, field, value):
    portfolio.buy(10, 100)
    before = vars(portfolio).copy()
    arguments = dict(quantity=1, price=100, fee=0)
    arguments[field] = value
    with pytest.raises(ValueError):
        getattr(portfolio, side)(**arguments)
    assert vars(portfolio) == before


def test_oversell_preserves_state(portfolio):
    portfolio.buy(2, 100)
    before = vars(portfolio).copy()
    with pytest.raises(ValueError):
        portfolio.sell(3, 100)
    assert vars(portfolio) == before


@pytest.mark.parametrize("scenario", ["buy_product", "average_cost", "sell_product", "cash_sum", "fee_sum"])
def test_arithmetic_overflow_is_atomic(scenario):
    p = Portfolio(1e308)
    if scenario == "buy_product":
        action = lambda: p.buy(10, 1e308)
    elif scenario == "average_cost":
        p = Portfolio(1.6e308)
        p.buy(2, 6e307)
        p.sell(1, 1e308)
        action = lambda: p.buy(1, 1.3e308)
    elif scenario == "sell_product":
        p.buy(10, 1)
        action = lambda: p.sell(10, 1e308)
    elif scenario == "cash_sum":
        p.buy(1, 1)
        action = lambda: p.sell(1, 1e308)
    else:
        p.buy(1, 1, fee=8e307)
        p.sell(1, 1e308)
        action = lambda: p.buy(1, 1, fee=1e308)
    before = vars(p).copy()
    with pytest.raises(ValueError):
        action()
    assert vars(p) == before


from quantlab.exceptions import FinancialRejection, InsufficientCashError, InsufficientPositionError

@pytest.mark.parametrize("case", ["buy", "position", "sell_fee"])
def test_specific_financial_rejections(case):
    p=Portfolio(100)
    if case == "sell_fee":
        p.buy(1,100)
    before=vars(p).copy()
    expected=InsufficientPositionError if case == "position" else InsufficientCashError
    with pytest.raises(expected,match="requested.*available"):
        if case == "buy": p.buy(1,100,1)
        elif case == "position": p.sell(1,100)
        else: p.sell(1,10,20)
    assert vars(p)==before

@pytest.mark.parametrize("quantity,price,fee", [(True,1,0),(1,0,0),(1,1,-1),(10,1e308,0)])
def test_nonfinancial_errors_stay_nonfinancial(quantity,price,fee):
    p=Portfolio(100); before=vars(p).copy()
    with pytest.raises(ValueError) as caught:
        p.buy(quantity,price,fee)
    assert not isinstance(caught.value,FinancialRejection)
    assert vars(p)==before
