# Lesson1 — first exercise, no solution yet

An exchange matches eligible orders; a broker routes your order. A market order prioritizes execution over a guaranteed price. A limit order constrains price and may remain unfilled. Bid is the best displayed buying quote, ask the best selling quote; spread=ask−bid. OHLCV summarizes observations and does not reveal the full order sequence, queue priority or your possible fill.

Example: bid99.90, ask100.10 gives spread0.20. Buying10 shares at100.10 costs1001 before fees; immediately marking at99.90 gives999. A bar with high102 and low98 cannot tell you whether a stop or target was crossed first. No trading advantage follows from a low modeled spread alone.

Simple return r=P_t/P_(t−1)−1; log return g=log(P_t/P_(t−1)). From100 to110: r=10%, g≈9.531%. Two simple returns compound via product(1+r); log returns add. A raw ex-dividend price drop is not the entire shareholder outcome; cash entitlement must be accounted separately.

Exercise: implement validate_ohlcv(frame) in src/quantlab/data.py yourself. Require a nonempty DataFrame with a unique ordered DatetimeIndex, open/high/low/close/volume, finite positive prices, nonnegative volume, high>=all prices and low<=all prices. Reject rather than silently sort, drop or interpolate bad records. Do not mutate the caller's data. Use a hand-made fixture first, not an API download.

Acceptance: valid three-bar fixture passes unchanged; empty frame, duplicate/out-of-order dates, missing columns, NaN, negative volume, zero prices and invalid OHLC geometry fail with useful errors. Add pytest cases; no model or backtest needed. Submit your implementation for review. Explain: why is sorting a damaged source not the same as validating it, and why is an adjusted close unsuitable as a historical executable fill?
