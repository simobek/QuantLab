# Extraction verification —12/12/26

4 tests passed in1.93s using ALGT/.venv/Scripts/python.exe with working directory QuantLab. Checks:31 copies match their hashes; all31 originals still match; data/engine imports resolve inside QuantLab/legacy_algt; both local daily datasets expose QQQ/SPY and load2728 rows each; new core has no Backtrader implementation or copied credential files; Streamlit AppTest startup has no exception. No Run-backtest button clicked, no market-data download or orders.

No old file moved or edited. No full ALGT regression suite or full research-corpus hash audit claimed in this extraction. Full historical archives and frozen prospective/research records remain in ALGT. No .venv, API files, credentials or caches copied. Fresh standalone dependency installation is not verified; optional legacy dependencies are needed to run its app. Missing intraday/CFD collections remain explicitly outside the copied sample.

The new package is a scaffold only. A standalone copy of the legacy app is provided for reference, not mislabeled as the requested from-scratch engine. ML, Docker, CI and a newly implemented engine remain future work. No Git commit, remote push, deployment or external publication performed.
