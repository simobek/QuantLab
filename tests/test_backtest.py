import pandas as pd
import pytest
from quantlab.backtest import BacktestEngine
from quantlab.execution import ExecutionEngine
from quantlab.orders import Order, Side
from quantlab.portfolio import Portfolio
from quantlab.exceptions import FinancialRejection, InsufficientCashError, InsufficientPositionError

@pytest.fixture
def data():
    return pd.DataFrame(dict(open=[10.,20.,30.], high=[15.,25.,35.], low=[9.,19.,29.], close=[12.,22.,32.], volume=[100,100,100]), index=pd.to_datetime(["2025-01-03","2025-01-06","2025-01-07"]).rename("session"))

def test_sequential_rejections_and_next_session(data):
    p=Portfolio(100)
    orders=[Order(Side.BUY,10,data.index[0]), Order(Side.BUY,3,data.index[0]), Order(Side.BUY,3,data.index[0]), Order(Side.SELL,1,data.index[1]), Order(Side.BUY,1,data.index[2])]
    result=BacktestEngine(p,ExecutionEngine()).run(data,orders)
    pd.testing.assert_index_equal(result.equity_curve.index,data.index)
    assert result.equity_curve.quantity.tolist()==[0,3,2]
    assert result.equity_curve.cash.tolist()==pytest.approx([100,40,70])
    assert result.equity_curve.equity.tolist()==pytest.approx([100,106,134])

@pytest.mark.parametrize("bad", [object(), Order(Side.BUY,1,pd.Timestamp("2025-01-04"))])
def test_preflight_atomic(data,bad):
    p=Portfolio(100); before=vars(p).copy()
    with pytest.raises((TypeError,ValueError)):
        BacktestEngine(p,ExecutionEngine()).run(data,[Order(Side.BUY,1,data.index[0]),bad])
    assert vars(p)==before

@pytest.mark.parametrize("error", [ValueError("bad validation"),RuntimeError("programming"),OverflowError("overflow")])
def test_unexpected_errors_propagate(data,error):
    class BrokenPortfolio(Portfolio):
        def apply_fill(self,fill):
            raise error
    with pytest.raises(type(error),match=str(error)):
        BacktestEngine(BrokenPortfolio(100),ExecutionEngine()).run(data,[Order(Side.BUY,1,data.index[0])])

def test_bad_dataset_atomic(data):
    p=Portfolio(100); before=vars(p).copy(); data.iloc[1,0]=-1
    with pytest.raises(ValueError):
        BacktestEngine(p,ExecutionEngine()).run(data,[])
    assert vars(p)==before

def test_costs_and_no_double_execution(data):
    p=Portfolio(100)
    result=BacktestEngine(p,ExecutionEngine(slippage_bps=100,fixed_commission=1,commission_bps=100)).run(data,[Order(Side.BUY,2,data.index[0])])
    assert p.cash==pytest.approx(58.196)
    assert p.total_fees==pytest.approx(1.404)
    assert result.equity_curve.equity.iloc[-1]==pytest.approx(122.196)
    assert p.quantity==2


from quantlab.results import BacktestResult, RejectedOrder
from quantlab.exceptions import OrderRejectedError


def test_structured_audit_trail(data):
    orders=[Order(Side.BUY,10,data.index[0]),Order(Side.BUY,2,data.index[0]),Order(Side.SELL,5,data.index[1]),Order(Side.BUY,1,data.index[-1])]
    result=BacktestEngine(Portfolio(100),ExecutionEngine()).run(data,orders)
    assert isinstance(result,BacktestResult)
    assert len(result.fills)==1
    assert result.fills[0].executed_at==data.index[1]
    assert result.fills[0].quantity==2
    assert [r.order for r in result.rejected_orders]==[orders[0],orders[2]]
    assert all(isinstance(r,RejectedOrder) for r in result.rejected_orders)
    assert result.rejected_orders[0].rejected_at==data.index[1]
    assert "Insufficient cash" in result.rejected_orders[0].reason
    assert "Insufficient shares" in result.rejected_orders[1].reason
    assert result.pending_orders==(orders[-1],)


def test_single_use(data):
    p=Portfolio(100); engine=BacktestEngine(p,ExecutionEngine())
    engine.run(data,[Order(Side.BUY,1,data.index[0])])
    before=vars(p).copy()
    with pytest.raises(RuntimeError,match="already been used"):
        engine.run(data,[])
    assert vars(p)==before


@pytest.mark.parametrize("invalid", ["data","orders"])
def test_preflight_failure_allows_corrected_run(data,invalid):
    engine=BacktestEngine(Portfolio(100),ExecutionEngine())
    bad=data.copy(); bad.iloc[0,0]=-1
    with pytest.raises((ValueError,TypeError)):
        engine.run(bad if invalid=="data" else data, [] if invalid=="data" else [object()])
    assert isinstance(engine.run(data,[]),BacktestResult)


def test_runtime_failure_consumes_engine(data):
    class BrokenExecution(ExecutionEngine):
        def execute(self,**kwargs):
            raise RuntimeError("execution failed")
    engine=BacktestEngine(Portfolio(100),BrokenExecution())
    with pytest.raises(RuntimeError,match="execution failed"):
        engine.run(data,[Order(Side.BUY,1,data.index[0])])
    with pytest.raises(RuntimeError,match="already been used"):
        engine.run(data,[])


def test_single_session_orders_remain_pending(data):
    session=data.iloc[:1]
    order=Order(Side.BUY,1,session.index[0])
    result=BacktestEngine(Portfolio(100),ExecutionEngine()).run(session,[order])
    assert result.fills==()
    assert result.rejected_orders==()
    assert result.pending_orders==(order,)
