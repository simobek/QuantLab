"""Extraction checks only; no strategy performance or exercise solution."""
from pathlib import Path
import hashlib
import json
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'legacy_algt'))
requires_legacy = pytest.mark.skipif(
    not (ROOT / 'legacy_algt').is_dir(),
    reason='Legacy reference is local only and excluded from GitHub',
)

@requires_legacy
def test_reference_files_are_exact_copies_and_originals_unchanged():
    manifest=json.loads((ROOT/'docs/EXTRACTION_MANIFEST.json').read_text(encoding='utf-8'))
    for record in manifest['files']:
        candidates=[ROOT/record['copy']]
        if Path(record['original']).exists(): candidates.append(Path(record['original']))
        for path in candidates:
            assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']

@requires_legacy
def test_legacy_data_and_imports_resolve_inside_new_project():
    pytest.importorskip('backtrader')
    import algt.data as data
    import algt.engine as engine
    assert Path(data.ROOT).resolve()==(ROOT/'legacy_algt').resolve()
    assert Path(engine.__file__).resolve().is_relative_to(ROOT)
    for dataset in list(data.DATASETS)[:2]:
        assert data.symbols(dataset)==['QQQ','SPY']
        for symbol in ['QQQ','SPY']:
            frame, provenance=data.load_daily(dataset,symbol)
            assert len(frame)==2728 and provenance['rows']==len(frame)

def test_new_core_has_no_framework_engine_or_copied_secrets():
    source=(ROOT/'src/quantlab/__init__.py').read_text(encoding='utf-8')
    assert 'import backtrader' not in source
    assert not (ROOT/'api.env').exists()
    assert not (ROOT/'apiAlpaca.txt').exists()
    assert not (ROOT/'legacy_algt/api.env').exists()
    assert not (ROOT/'legacy_algt/apiAlpaca.txt').exists()

@requires_legacy
def test_legacy_dashboard_startup_without_running_a_backtest():
    pytest.importorskip('backtrader')
    pytest.importorskip('streamlit')
    from streamlit.testing.v1 import AppTest
    app=AppTest.from_file(str(ROOT/'legacy_algt/app.py'),default_timeout=30).run()
    assert not app.exception
