#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Crypto Blacklight — 1-Minute MAE Blindspot & Sub-5m Scalping Decay Quick Screener (MIT License)
Reference Methodology: https://crypto-blacklight.pages.dev/en/research/1m-candle-mae-audit-methodology/
Usage:
  python scripts/mae_quick_check.py --input datasets/audits-index.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def screen_record(rec: dict) -> dict:
    m = rec.get("metrics", rec)
    mdd = float(m.get("official_mdd_pct") or 0.0)
    mae = float(m.get("strict_1m_mae_pct") or 0.0)
    hold = float(m.get("median_hold_minutes") or 0.0)
    gap = round(mae / mdd, 2) if mdd > 0 else 0.0
    flags = []
    if mae >= 30.0:
        flags.append("SEVERE_INTRADAY_MAE_OVER_30PCT")
    if gap >= 2.5:
        flags.append("CLOSED_MDD_BLINDSPOT_OVER_2.5X")
    if 0 < hold < 5.0:
        flags.append("SUB_5M_SCALPING_TAKER_DECAY")
    return {
        "name": rec.get("name") or rec.get("slug") or "Unknown",
        "official_mdd_pct": mdd,
        "strict_1m_mae_pct": mae,
        "mae_mdd_ratio": gap,
        "median_hold_min": hold,
        "flags": flags or ["PASS_BASIC_SCREEN"],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Screen copy-trading metrics for 1m MAE blindspots and sub-5m slippage decay.")
    ap.add_argument("--input", required=True, help="Path to audits-index.json")
    args = ap.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        items = data.get("deep_1m_kline_audits") or data.get("audits") or []
    else:
        items = data
    print(f"{'Account':<28} {'MDD%':>7} {'1mMAE%':>8} {'Ratio':>6} {'Hold(m)':>8}  Flags")
    print("-" * 88)
    for item in items:
        r = screen_record(item)
        print(
            f"{r['name'][:27]:<28} {r['official_mdd_pct']:>7.2f} {-r['strict_1m_mae_pct']:>8.2f} "
            f"{r['mae_mdd_ratio']:>5.2f}x {r['median_hold_min']:>8.1f}  {', '.join(r['flags'])}"
        )
    print(f"\nFull interactive calculator & methodology: https://crypto-blacklight.pages.dev/en/tools/copy-slippage-calculator/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
