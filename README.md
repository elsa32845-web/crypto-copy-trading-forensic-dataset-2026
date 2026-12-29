# Crypto Blacklight Open Copy-Trading Forensic Dataset (2026)

[![Live Forensic Hub](https://img.shields.io/badge/Live_Hub-Crypto_Blacklight-8b5cf6)](https://crypto-blacklight.pages.dev/en/)
[![1-Year Pass Rate: 0.25%](https://img.shields.io/badge/2026_Pass_Rate-0.25%25_(1%2F407)-ef4444)](https://crypto-blacklight.pages.dev/en/research/2026-copy-trading-survival-report/)
[![Methodology: 1m MAE](https://img.shields.io/badge/Methodology-1m_OHLCV_MAE-10b981)](https://crypto-blacklight.pages.dev/en/research/1m-candle-mae-audit-methodology/)
[![Dataset License: CC-BY-4.0](https://img.shields.io/badge/Data_License-CC--BY--4.0-blue)](./LICENSE)

Open empirical dataset and 1-minute K-line Maximum Adverse Excursion (MAE) screening scripts published by **[Crypto Blacklight (幣圈驗鈔機)](https://crypto-blacklight.pages.dev/en/)**.

## Key Empirical Findings (December 2026 · 33 Venues · 407 Audited Leaders)
- **Strict 1-Year Institutional Pass Rate (`>=365d`, `ROI>=80%`, `MDD<=20%`)**: **1 / 407 (0.25%)** (De-identified `Protected Wave Core #A1`), 1 Conditional (`Protected Watchlist #C1`), 405 Rejected (`99.51%`).
- **Hidden Intraday 1m MAE vs. Official Closed MDD**: Nominal `3.69%–14.35%` closed MDD masked **`-68.97%` to `-72.13%`** intraday unrealized floating drawdown on 1-minute candles.
- **Disclosed Copier PnL Reality (229-Leader Snapshot)**: Among 138 leaders disclosing copier PnL, **58 (42.0%)** caused net copier losses totaling **`-$2,621,662.27`**.
- **Automated Bot Copyability**: Only **7 / 229 (3.1%)** qualified after execution-delay and Taker-fee decay screens.

## Repository Structure
- `datasets/global-census-2026.json` — Aggregated 33-venue census metrics and venue-level breakdowns.
- `datasets/directory-top60.csv` & `datasets/directory-top60.json` — Curated multi-exchange audited leaderboard table.
- `datasets/audits-index.json` — Summary metrics from 1-minute K-line replayed accounts (6 deep audits).
- `scripts/mae_quick_check.py` — Zero-dependency Python CLI screener for MAE/MDD blindspot ratios and sub-5-minute scalping decay.
- `read_only_risk_guard/` — Auditable non-custodial permission firewall (`risk_guard.py` + `Dockerfile` + `docker-compose.yml`) enforcing zero withdrawal rights, Unit-NAV `-11.5%` / `-18.0%` circuit breakers, and 100% fee-credit carryforward.
- `.zenodo.json`, `kaggle/dataset-metadata.json`, `huggingface/README.md` — Ready-to-publish academic DOI & open-data registry manifests.

## Quick Start (Zero External Dependencies)
```bash
python scripts/mae_quick_check.py --input datasets/audits-index.json
python read_only_risk_guard/risk_guard.py --self-test
```

## Interactive Web Tools & Full Research
- [2026 Global Copy-Trading Survival Report](https://crypto-blacklight.pages.dev/en/research/2026-copy-trading-survival-report/)
- [33-Venue Interactive Copy-Trader Directory](https://crypto-blacklight.pages.dev/en/directory/)
- [Slippage & Honest Exchange VIP Fee Calculator](https://crypto-blacklight.pages.dev/en/tools/copy-slippage-calculator/)
- [Hyperliquid vs. CEX Copy-Trading Comparison](https://crypto-blacklight.pages.dev/en/compare/hyperliquid-vault-vs-cex-copy-trading/)
- [Embeddable Census Widgets & BibTeX Citations](https://crypto-blacklight.pages.dev/en/embed/)
- [Machine-Readable LLM Reference (`/llms.txt`)](https://crypto-blacklight.pages.dev/llms.txt)

## Compliance & Disclaimer
This repository contains empirical quantitative research and open software tools only. Nothing herein constitutes investment advice, financial promotion, or a return guarantee. Past simulated capacity performance (`SIMULATED_CAPACITY`) is strictly separated from live accounts (`LIVE_ACCOUNT`) per GIPS principles.
