# Entry filters on the bots' designs, round 2 (the Supertrend family): the finalists (frozen)

Written 2026-11-29 07:39 UTC, before T0, T1, T2 or the forward window was computed for anything. The sha256 of this file is in `FINALISTS.md.sha256`.

| Base | Finalist | Rule | Development score | Confirmed score |
|---|---|---|---|---|
| Gold V3-lite | none | no filter improved it | | |
| Gold Top 1 | `ST-H4` | ST-H4: the Supertrend (10, 3) trend of the bar is +1 for a long, -1 for a short, on closed H4 bars | 8.070 | 7.971 |
| Gold Top 1 | `PPST-H1` | PPST-H1: the Pivot Point SuperTrend trend is +1 for a long, -1 for a short, on closed H1 bars | 6.913 | 6.732 |
| Gold Top 2 | `SMB-D1` | SMB-D1: the last break (BOS or CHoCH) of Smart Money Breakout was bullish for a long, bearish for a short, on closed D1 bars | 9.767 | 9.835 |
| Gold Top 2 | `PPST-D1&RMI-D1` | PPST-D1: the Pivot Point SuperTrend trend is +1 for a long, -1 for a short, on closed D1 bars AND RMI-D1: the RMI Trend Sniper state is positive for a long, negative for a short, on closed D1 bars | 9.036 | 8.940 |
| BTC Top 2 | none | no filter improved it | | |
| BTC Turtle System 2 + bot votes | `PSX-H1&SMB-H4` | PSX-H1: Precision Sniper's trend state: fast EMA above slow EMA and close above trend EMA for a long, the mirror for a short, on closed H1 bars AND SMB-H4: the last break (BOS or CHoCH) of Smart Money Breakout was bullish for a long, bearish for a short, on closed H4 bars | 4.354 |  |
| BTC Turtle System 2 + bot votes | `SMB-H4&ADX20-H4` | SMB-H4: the last break (BOS or CHoCH) of Smart Money Breakout was bullish for a long, bearish for a short, on closed H4 bars AND ADX20-H4: ADX(14, 14) is above 20 (both sides then, neither otherwise), on closed H4 bars | 4.284 |  |
| Gold Top 2 + SLOPE100-D1 | `SMB-D1` | SLOPE100-D1 (the stacked base's filter) AND SMB-D1: the last break (BOS or CHoCH) of Smart Money Breakout was bullish for a long, bearish for a short, on closed D1 bars | 9.682 | 9.801 |
| Gold Top 2 + MSD-D1 | none | no filter improved it | | |

Stage 2 (PREREG 3.3), the pairs chosen from the singles' Development ranking:

- Gold V3-lite: `SMB-H1&SMB-D1`, `SMB-H4&SMB-D1`, `SMB-H1&SMB-H4`
- Gold Top 1: `ST-H4&PPST-H1`, `ST-H4&PPST-H4`, `PPST-H1&PPST-H4`
- Gold Top 2: `RMI-D1&SMB-D1`, `PPST-D1&SMB-D1`, `PPST-D1&RMI-D1`
- BTC Top 2: none (fewer than two eligible singles beat the base)
- BTC Turtle System 2 + bot votes: `PSX-H1&SMB-H4`, `SMB-H4&ADX20-H4`, `PSX-H1&ADX20-H4`
- Gold Top 2 + SLOPE100-D1: none (fewer than two eligible singles beat the base)
- Gold Top 2 + MSD-D1: `ST-H4&PMAX-H4`, `ST-H4&ST-D1`, `ST-D1&PMAX-H4`

Selection: `selection.csv`, sha256 92c75fc0236c616f3c777dd1b062209e31a119b64eaa5f5fd130b1effed8cd59; audited in `AUDIT.md`.

Code (git blob ids):

- `backtesting/research/bot_filters2.py`: f71b1618dbbff71c5de86f6e5c12571c9fff1f56
- `backtesting/research/bot_filters.py`: c764f3950866aff031cff434a639911906c555f9
- `backtesting/engine/fast.py`: e1af1565877d0267b38a9f39c62821d115a1f3ff
- `backtesting/engine/kernels.py`: dcd7b4ed4d28ca85b47f2314e732426c840a87e3
- `backtesting/research/tradeiq_ind.py`: 2a6483a415eb50b9b5e067fe899f4922e085ce9f
- `backtesting/research/tradeiq_market.py`: dc784854b60c0bcb4b01b189b8a7cd5516267b04
- `backtesting/research/tradeiq.py`: d0ad7f06a2268eb14d99d78965edc789a3aba125
- `backtesting/research/external.py`: 5f037a44b07e954cd0a857e677914eec42205c90
- `backtesting/research/final10.py`: 5e675ee0774ef6f7a22bca7794571503d3ee4b59
- `backtesting/research/tradeiq3_ind_at.py`: 7c4db655d08ebc13db75087f3b2f91f3f7101c8e
- `backtesting/research/tradeiq3_ind_pmax.py`: cf11f7780def37fc90e810272d26289248cb0867
- `backtesting/research/tradeiq3_ind_ppst.py`: e5615672104308d4557cc8a68707ae29b62a879d
- `backtesting/research/tradeiq3_ind_rmi.py`: a3177ee23a8ac28bfd5e0f659a74781bfc342418
- `backtesting/research/tradeiq3_ind_smb.py`: 08f41ae7875d8625afac5720ba35b171a3d3f843
- `backtesting/research/tradeiq3_ind_st.py`: c8118961851e907f4ba701cbd5b43ef6ac5ce5d0
- `backtesting/research/tradeiq3_ind_vst.py`: f68e38651adaa48311310b6716a2941a3709ae63
- `backtesting/research/tradeiq2_ind_coil.py`: 2d734f1864c5313bfc77d399c1abf52dc98572eb
- `backtesting/research/tradeiq2_ind_msd.py`: 6dc2ce35e979fd762b8764480fc4a8364b9b4738

Interpreter and libraries:

- python: 3.10.11
- numpy: 1.26.3
- pandas: 2.1.4
- numba: 0.66.0
