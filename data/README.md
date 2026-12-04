# Data

No price data is shipped with this repo. The scripts read from a local folder of parquet files, set with the `AUDITS_LAKE` environment variable (default: `data/lake/` in this repo, which is git-ignored).

Layout:

```
$AUDITS_LAKE/
  fx/{SYMBOL}/{TIMEFRAME}/{YEAR}.parquet          e.g. fx/EURUSD/H1/2015.parquet, fx/XAUUSD/D1/2020.parquet
  futures/{SYMBOL}/{TIMEFRAME}/{YEAR}.parquet     NQ, ES, YM, RTY continuous contracts (M1)
```

Each file has columns `ts` (UTC timestamp), `open`, `high`, `low`, `close`, `volume`, one row per bar.

What each audit needs:

| Audit | Data | Source used |
|---|---|---|
| ict-mentorship | H1 for 10 FX pairs from 2005; M1 EURUSD, GBPUSD, USDJPY from 2010; M1 NQ, ES, YM (and RTY for the holdout) from 2010 | Dukascopy (FX), continuous futures (index) |
| xau-markov | D1 XAUUSD from 2003 (the first years are used only to fit the model) | Dukascopy |
| dsi-drift | Ticks and M1 for Drift Switch Index 10/20/30 | Your own Deriv demo MT5 terminal, via `dsi-drift/src/fetch_ticks*.py` (writes to `dsi-drift/data/`) |

Dukascopy publishes free historical data. Any tool that downloads it to bars and writes the layout above will work.
