# QuantLab

This project was separated from ALGT on12/12/26. It is a learning project, not a completed from-scratch engine.

- `legacy_algt/` (local only; excluded from GitHub): standalone copy of the existing Streamlit/Backtrader application, utilities and four small daily QQQ/SPY sample files. Its original README and code are retained unchanged. Backtrader belongs only to this legacy reference.
- `src/quantlab/`: clean package reserved for your own engine; currently no engine or strategy implementation.
- `docs/`: overlap assessment, proposed architecture, six-week roadmap and first exercise.
- `tests/`: extraction/integrity smoke tests; no profitability assertions.

## Install the learning skeleton

```powershell
cd C:\Users\OMEN\Desktop\QuantLab
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -q
```

## Run the extracted legacy dashboard (local copy only)

```powershell
.\.venv\Scripts\python.exe -m pip install -r legacy_algt/requirements.txt
cd legacy_algt
..\.venv\Scripts\python.exe -m streamlit run app.py
```

The legacy app uses its copied daily data. No full intraday collection, CFD proxy dataset, research outputs or broker credentials were copied. Some legacy menus refer to unavailable dataset categories; these are not newly supplied capabilities. ETF samples retain ALGT's unresolved price/adjustment limitations and are development data, not untouched validation or certified shareholder total return.

For the new learning core, yfinance/ML/dashboard dependencies are optional extras; no downloader, ML model, Docker image or CI pipeline has been implemented yet. Do not treat the old Backtrader app as meeting the from-scratch requirement. Follow docs/LESSON_01.md and submit your attempt before we implement solutions. No live or paper-trading integration is included.

ALGT remains unchanged at its original location. Existing audits, frozen experiments and prospective protocol stay there; their claims do not transfer to this new project. This extraction did not review your GitHub or begin the full mentoring syllabus: this pass assesses existing code and separates it. See docs/EXISTING_FEATURES.md.

Legacy-specific tests skip when the local legacy folder or its optional dependencies are absent. The four extraction checks passed using the existing ALGT Python environment; installation in a fresh environment and Docker/CI have not been tested or implemented. Original-source verification is performed when ALGT is available, without requiring it to run the copied app elsewhere.
