#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Crypto Blacklight — Zero-Withdrawal Non-Custodial Risk Guard & Unit-NAV Circuit Breaker (MIT License)
100% open-source, auditable, zero external dependencies.

Capabilities:
1. API Key Permission Firewall: Hard-rejects (exit code 2) any exchange API / wallet config
   that grants withdrawal or internal-transfer permissions.
2. Unit-NAV Dual-Tier Circuit Breaker Monitor:
   - Tracks Unit-NAV immune to mid-period deposits/withdrawals.
   - Tier 1 (-11.5% drawdown from Unit-NAV HWM) -> DE_RISK_0.50X
   - Tier 2 (-18.0% drawdown from Unit-NAV HWM) -> HARD_HALT_FLATTEN_48H_LOCK
3. Isolated High-Water Mark (HWM) + 100% Fee-Credit Carryforward Calculator (zero double-dipping).

Usage:
  python risk_guard.py --self-test
  python risk_guard.py --check-json sample_state.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

TIER1_DD_PCT = -11.5
TIER2_DD_PCT = -18.0
COOLDOWN_HOURS = 48
PERF_FEE_RATE = 0.10


def verify_non_custodial_permissions(perms: dict[str, Any]) -> tuple[bool, list[str]]:
    """Reject any key/wallet state that enables withdrawals or internal transfers."""
    violations: list[str] = []
    forbidden_flags = (
        "canWithdraw",
        "enableWithdrawals",
        "withdraw",
        "enableInternalTransfer",
        "internalTransfer",
        "universalTransfer",
    )
    for flag in forbidden_flags:
        if bool(perms.get(flag, False)):
            violations.append(f"FORBIDDEN_PERMISSION_ENABLED:{flag}")
    if perms.get("walletType") == "LEGACY_5PCT_POOLED_VAULT":
        violations.append("FORBIDDEN_WALLET_TYPE:LEGACY_5PCT_POOLED_VAULT")
    return (len(violations) == 0), violations


def evaluate_unit_nav_circuit_breaker(
    unit_nav_current: float,
    unit_nav_hwm: float,
) -> dict[str, Any]:
    """Compute Unit-NAV drawdown % and return INSTITUTIONAL_SHIELD circuit-breaker state."""
    if unit_nav_hwm <= 0:
        raise ValueError("unit_nav_hwm must be positive")
    dd_pct = ((unit_nav_current / unit_nav_hwm) - 1.0) * 100.0
    if dd_pct <= TIER2_DD_PCT:
        action = "TIER2_HARD_HALT_FLATTEN_ALL"
        exposure_mult = 0.0
        lock_hours = COOLDOWN_HOURS
    elif dd_pct <= TIER1_DD_PCT:
        action = "TIER1_DERISK_HALF_EXPOSURE"
        exposure_mult = 0.50
        lock_hours = 0
    else:
        action = "NORMAL_OPERATION"
        exposure_mult = 1.00
        lock_hours = 0
    return {
        "unit_nav_current": round(unit_nav_current, 6),
        "unit_nav_hwm": round(unit_nav_hwm, 6),
        "drawdown_pct": round(dd_pct, 2),
        "circuit_breaker_action": action,
        "target_exposure_multiplier": exposure_mult,
        "mandatory_cooldown_hours": lock_hours,
    }


def settle_hwm_with_fee_credit(
    net_profit_above_hwm_usd: float,
    accumulated_rebate_credit_usd: float,
) -> dict[str, float]:
    """Isolated 10% HWM fee settlement with 100% exchange-rebate fee-credit carryforward."""
    gross_perf_fee = max(0.0, net_profit_above_hwm_usd) * PERF_FEE_RATE
    applied_credit = min(gross_perf_fee, max(0.0, accumulated_rebate_credit_usd))
    payable_fee = round(gross_perf_fee - applied_credit, 2)
    carryforward_credit = round(max(0.0, accumulated_rebate_credit_usd - applied_credit), 2)
    return {
        "gross_performance_fee_usd": round(gross_perf_fee, 2),
        "rebate_credit_offset_usd": round(applied_credit, 2),
        "net_payable_fee_usd": payable_fee,
        "remaining_credit_carryforward_usd": carryforward_credit,
    }


def run_self_test() -> int:
    # 1. Must block withdrawal-enabled API key
    ok_bad, viols = verify_non_custodial_permissions({"enableReading": True, "enableFutures": True, "enableWithdrawals": True})
    assert not ok_bad and "FORBIDDEN_PERMISSION_ENABLED:enableWithdrawals" in viols

    # 2. Must accept trade/read-only Agent Wallet or API key
    ok_good, viols2 = verify_non_custodial_permissions({"enableReading": True, "enableFutures": True, "enableWithdrawals": False})
    assert ok_good and not viols2

    # 3. Circuit breaker tiers
    s_norm = evaluate_unit_nav_circuit_breaker(94.0, 100.0)
    assert s_norm["circuit_breaker_action"] == "NORMAL_OPERATION" and s_norm["target_exposure_multiplier"] == 1.0
    s_t1 = evaluate_unit_nav_circuit_breaker(88.0, 100.0)
    assert s_t1["circuit_breaker_action"] == "TIER1_DERISK_HALF_EXPOSURE" and s_t1["target_exposure_multiplier"] == 0.5
    s_t2 = evaluate_unit_nav_circuit_breaker(81.5, 100.0)
    assert s_t2["circuit_breaker_action"] == "TIER2_HARD_HALT_FLATTEN_ALL" and s_t2["mandatory_cooldown_hours"] == 48

    # 4. HWM + 100% rebate credit carryforward
    fee_res = settle_hwm_with_fee_credit(net_profit_above_hwm_usd=1200.0, accumulated_rebate_credit_usd=150.0)
    assert fee_res["gross_performance_fee_usd"] == 120.0
    assert fee_res["net_payable_fee_usd"] == 0.0
    assert fee_res["remaining_credit_carryforward_usd"] == 30.0

    print("[PASS] Zero-Withdrawal Risk Guard self-test passed (Permission Firewall + Unit-NAV -11.5%/-18.0% + HWM Fee-Credit).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Crypto Blacklight Zero-Withdrawal Non-Custodial Risk Guard")
    ap.add_argument("--self-test", action="store_true", help="Run built-in deterministic safety assertions")
    ap.add_argument("--check-json", help="Path to account state JSON {permissions, unit_nav_current, unit_nav_hwm, profit_above_hwm_usd, rebate_credit_usd}")
    args = ap.parse_args()

    if args.self_test or not args.check_json:
        return run_self_test()

    state = json.loads(Path(args.check_json).read_text(encoding="utf-8"))
    ok_perm, viols = verify_non_custodial_permissions(state.get("permissions", {}))
    if not ok_perm:
        print(json.dumps({"status": "REJECTED_UNSAFE_KEY", "violations": viols}, indent=2))
        return 2

    cb = evaluate_unit_nav_circuit_breaker(float(state["unit_nav_current"]), float(state["unit_nav_hwm"]))
    fee = settle_hwm_with_fee_credit(float(state.get("profit_above_hwm_usd", 0.0)), float(state.get("rebate_credit_usd", 0.0)))
    print(json.dumps({"status": "VERIFIED_NON_CUSTODIAL", "circuit_breaker": cb, "fee_accounting": fee}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
