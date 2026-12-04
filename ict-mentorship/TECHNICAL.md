# ict-mentorship

Study of the ICT 2016–17 mentorship (12 months, 115 episodes) → a codified, testable variant.

| Path | What |
|---|---|
| `transcripts/` | Raw episode transcripts, `MNN/MNN-ENN - Title.txt` |
| `notes/` | Study notes: month summaries, concept files, contradictions, discretion log, hypotheses (H1–H72), model draft |
| `ictlab/` | Primitives: NY-clock bars (`data`), swings (`swings`), FVG/OB/breaker detectors (`arrays`), IPDA levels + order-flow bias (`levels`), SMT (`smt`), barrier races on D1 resolved on H1 (`path`), clustered-bootstrap stats (`stats`) |
| `tests/` | No-lookahead tests: every event known before bar *m* must be identical when computed on data truncated at *m* |
| `research/` | Component tests against baselines; results in `research/results/` |

Data: a local lake at `$AUDITS_LAKE` (see `../data/README.md`) (Dukascopy H1 FX 2005–2026, M1 for EURUSD/GBPUSD/USDJPY 2010+). DXY is synthetic (5 of 6 ICE legs, SEK missing).

Conventions:
- FX trading day = 17:00→17:00 NY, labelled by its closing date. No Sunday bars.
- Every detector event has `known` = the first bar whose close makes it observable.
- Hit-rate claims are compared with the exact driftless random-walk barrier probability, not 50%.
- Trade-level tests include costs from the start.

```bash
python -m pytest -q tests
python research/daily_components.py
```
