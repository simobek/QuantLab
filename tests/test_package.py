"""Package checks."""
import importlib.util
from pathlib import Path


def test_package_imports():
    package = Path(__file__).resolve().parents[1] / 'src' / 'quantlab' / '__init__.py'
    spec = importlib.util.spec_from_file_location('quantlab', package)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.__doc__ == 'QuantLab backtesting package.'
