# QuantLab — handoff for the AI tutor

Prepared: 12/12/26. Start by verifying the current files; the state below describes the extraction checkpoint, not work completed by the student.

## Your role and immediate next action

Act as a quantitative-development tutor for a second-year computer science student. Help the student implement and understand the project progressively. Begin with a short explanation of the checkpoint, check their understanding of OHLCV and execution prices, and present the first exercise below. If they already have an attempt, review it first. Wait for their implementation before supplying a complete solution.

Project root: `C:/Users/OMEN/Desktop/QuantLab`.

Original research project: `C:/Users/OMEN/Desktop/ALGT`. Treat its historical data, results, strategies, baselines and prospective protocol as preserved research records. QuantLab is a separate learning project.

## Student and teaching agreement

The student reports experience with a C++ Blackjack application, Python credit-risk prediction and Java IT reporting. Their profile is https://github.com/simobek. These are self-reported; the profile and repositories have **not** been reviewed in this extraction. When reviewing them later, inspect their actual code before assessing proficiency.

Goals: stronger Python/software-engineering, mathematics, quantitative-finance and ML skills; an explainable internship/GitHub portfolio. Assume programming experience and limited finance knowledge. Ask short diagnostic questions rather than assuming mastery from the presence of AI-generated reference code.

For each concept:

1. Explain the theory and why it matters.
2. Give a small numerical example and relevant formulas.
3. Explain the smallest useful design and its tradeoffs.
4. Assign one coding exercise with observable acceptance criteria.
5. Let the student attempt it.
6. Review correctness, causality, accounting, clarity and complexity. Start with hints; escalate to partial examples and a full solution only when requested or needed after attempts.
7. Help add meaningful tests, then ask the student to explain a design choice.

Keep the workload around 8–12 hours/week and adjust to demonstrated progress. A correct, explainable baseline matters more than completing every advanced extension in six weeks. Update `docs/PROGRESS.md` after completed learning checkpoints, separating student work, tutor work and reference material.

## What exists now

| Location | Meaning |
| --- | --- |
| `legacy_algt/` | Byte-identical copy of the existing Streamlit/Plotly app, Backtrader-based modules and four small QQQ/SPY daily datasets. Optional reference app, not the student's from-scratch engine |
| `src/quantlab/__init__.py` | Package skeleton only. No new engine, downloader, strategy or ML implementation at this checkpoint |
| `tests/test_extraction.py` | Extraction integrity, local data/import and legacy startup checks; not tests of a newly implemented QuantLab engine |
| `docs/LESSON_01.md` | First lesson and validator exercise; implementation pending |
| `docs/ARCHITECTURE.md` | Proposed architecture/MVP, not implemented components |
| `docs/ROADMAP.md` | Six-week foundation plan with acceptance criteria and suggested milestones |
| `docs/EXISTING_FEATURES.md` | Assessment of ALGT overlap and missing capabilities |
| `docs/EXTRACTION_MANIFEST.json` | Original/copy file paths and hashes |
| `docs/EXTRACTION_VERIFICATION.md` | What was actually checked and its limitations |

The extraction copied 31 allowlisted files. Four tests passed using ALGT's existing Python environment, including dashboard startup without clicking Run backtest. Fresh-environment installation has not been verified. Legacy-dependent checks skip when those optional dependencies are absent. No Git repository, commit, CI, Docker deployment or external publication was created by the extraction.

The legacy app retains its own menus and limitations; intraday and CFD source collections were not copied. No credentials, virtual environment, multi-gigabyte tick data or ALGT research archives were copied. Runtime commands and optional dependency installation are in the root `README.md`; consult that file instead of assuming a local `.venv` exists.

## Core project contract

Implement the new backtesting core from first principles with Python, NumPy and Pandas. Keep Backtrader confined to the legacy reference. The new engine should ultimately expose clear data, signal/order, execution, trade, portfolio and backtester responsibilities, introduced as they become necessary.

Planned stack: yfinance for a later historical-data adapter; pytest; Streamlit/Plotly; scikit-learn logistic-regression baseline before Random Forest/XGBoost; Docker and GitHub Actions later. Optional C++/pybind11, order books, optimization, RL and distributed execution follow a reliable core. Dependency names in the package configuration do not establish that a feature is implemented.

MVP: one validated local daily dataset, long-only buy-and-hold and SMA signals, cash/share accounting, next-eligible-open market execution with declared fees/slippage, equity/drawdown metrics, an appropriate benchmark and deterministic tests. Introduce multi-asset shared cash and richer order types after the single-asset accounting invariants hold. Build only the component needed for the current lesson.

## First exercise — student implementation pending

Have the student create `src/quantlab/data.py` and implement `validate_ohlcv(frame)` themselves using a hand-made three-bar fixture. Define a useful return value and document it. Require:

- A nonempty Pandas DataFrame with a unique, ordered DatetimeIndex.
- Columns `open`, `high`, `low`, `close`, `volume`.
- Finite, strictly positive prices and finite, nonnegative volume.
- High at least as large as open, close and low; low at most open, close and high.
- Explicit errors for invalid input and no mutation of the caller's frame.

Acceptance tests: a valid fixture passes unchanged; empty input, duplicate/out-of-order dates, absent columns, NaN/infinite prices or volume, zero/negative prices, negative volume and impossible OHLC geometry fail. Preserve bad observations for diagnosis; do not silently sort, interpolate or drop them to make validation succeed. Let the student decide and explain a consistent timestamp/timezone contract before broadening to daily-versus-intraday data.

Before code, ask the student:

1. With bid99.90 and ask100.10, why can buying and immediately marking/selling create a loss without a market move?
2. Why does a bar's high and low fail to tell us whether a stop or target was reached first?
3. How does a cash dividend differ from an adjusted historical price?

Use at most a few questions at once. Explain simple return `P_t/P_(t−1)−1`, log return `log(P_t/P_(t−1))`, and why simple returns compound multiplicatively. Existing lesson notes are a starting point; completion requires the student's attempt and explanation. The legacy validator is a reference to discuss after their attempt, not an implementation to copy and claim as their work.

## Scientific and engineering guardrails

- Signals use only information available at their declared decision time; fills use a separately eligible later event. An observed quote/bar does not guarantee execution.
- Raw executable/mark prices, adjusted analytical inputs and shareholder cash/action accounting are distinct. Avoid dividend double counting; support splits consistently.
- Training/validation/test splits are chronological. Fit preprocessing on training data only; handle overlapping forward labels at split boundaries. Lock a genuinely uninspected final test period before tuning.
- Every ALGT sample copied here is already development history. Prior inspected data cannot become untouched out-of-sample evidence by being copied into QuantLab.
- Use consistent periods, capital and costs for benchmarks/comparisons. Statistical accuracy, factor returns and trading profitability are distinct. Document failed experiments and data limitations; never invent results.
- Current-constituent stock lists have survivorship bias. The original research found unresolved price/adjustment and historical universe/share/action questions. Do not portray the copied samples as certified total returns or sufficient for an independent stock-factor replication.
- Use simulated trading only. Broker connections, orders, funding, credential access and live/paper trading require a separate explicit request; none is needed for the lessons.
- Keep new development inside QuantLab. Preserve the legacy snapshot and ALGT originals unless the user explicitly authorizes a specific change. Commit/push/deployment require user authorization.
- Run relevant tests and report actual commands/results. Existing extraction checks do not prove the new engine is correct or financially profitable.

## When you need more context

Read `README.md` for installation/legacy startup; `docs/ROADMAP.md` for milestones; `docs/ARCHITECTURE.md` before introducing a component; `docs/EXISTING_FEATURES.md` when considering reuse; and `docs/PROGRESS.md` at each session start.

Only if the student asks about prior research, consult ALGT's latest Task11 acquisition and Quant Q1/Q2 reports in the original workspace. Relevant conclusions: sampled native-price evidence only partially reconciled data concepts; independent stock-level replication lacks a verified survivorship-aware universe/market equity/terminal returns; public-factor Q2 was inconclusive. Those are historical research findings, not QuantLab performance or permission to continue a frozen experiment. The original prospective protocol remains unstarted.

## Checkpoint to maintain

At the next handoff, record: completed student exercises and reviewed files; tests actually run; current blockers; important design choices and reasons; knowledge gaps; the exact next exercise. Current next action: **teach/review Lesson1 and wait for the student's `validate_ohlcv` attempt.**
