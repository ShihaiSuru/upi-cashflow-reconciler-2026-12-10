#!/usr/bin/env python3
"""
UPI Cashflow Reconciler & Forecaster for Indian MSMEs
Starter demo — pure Python, no external dependencies.

Demonstrates:
- Matching UPI inflows to open invoices
- Simple 30-day cash flow projection
- Working capital runway estimation
"""

from datetime import datetime, timedelta
from collections import defaultdict
import statistics

# ---------------------------------------------------------------------------
# Sample data (replace with real UPI CSV / bank statement in production)
# ---------------------------------------------------------------------------

sample_upi_transactions = [
    {"date": "2026-12-01", "amount": 25000, "vpa": "customer1@upi", "note": "INV-1042"},
    {"date": "2026-12-03", "amount": 18500, "vpa": "shop@okhdfcbank", "note": "Payment"},
    {"date": "2026-12-05", "amount": 42000, "vpa": "customer2@upi", "note": "INV-1045"},
    {"date": "2026-12-08", "amount": 12500, "vpa": "unknown@upi", "note": ""},
    {"date": "2026-12-10", "amount": 31000, "vpa": "customer1@upi", "note": "INV-1048"},
]

sample_invoices = [
    {"id": "INV-1042", "amount": 25000, "customer": "customer1", "due": "2026-12-05", "status": "open"},
    {"id": "INV-1045", "amount": 42000, "customer": "customer2", "due": "2026-12-10", "status": "open"},
    {"id": "INV-1048", "amount": 31000, "customer": "customer1", "due": "2026-12-15", "status": "open"},
    {"id": "INV-1050", "amount": 15000, "customer": "customer3", "due": "2026-12-20", "status": "open"},
]

# Historical daily net cash flow (last 30 days) for forecasting
historical_daily_net = [12000, -5000, 18000, 9000, -2000, 22000, 15000, -8000,
                        11000, 25000, -3000, 14000, 8000, 19000, -6000, 21000,
                        13000, 7000, -4000, 16000, 24000, -1000, 10000, 17000,
                        6000, -7000, 20000, 12000, 9000, 14000]

# ---------------------------------------------------------------------------
# Reconciliation
# ---------------------------------------------------------------------------

def reconcile_upi(transactions, invoices):
    """Match UPI payments to open invoices by amount + note or VPA pattern."""
    matched = []
    unmatched = []
    invoice_map = {inv["id"]: inv for inv in invoices if inv["status"] == "open"}

    for txn in transactions:
        matched_invoice = None

        # Priority 1: exact invoice ID in note
        if txn.get("note") and txn["note"] in invoice_map:
            inv = invoice_map[txn["note"]]
            if abs(inv["amount"] - txn["amount"]) < 1:  # allow 1 rupee tolerance
                matched_invoice = inv

        # Priority 2: amount match + customer hint in VPA
        if not matched_invoice:
            for inv in invoice_map.values():
                if abs(inv["amount"] - txn["amount"]) < 1 and inv["customer"] in txn["vpa"]:
                    matched_invoice = inv
                    break

        if matched_invoice:
            matched.append({"txn": txn, "invoice": matched_invoice})
            matched_invoice["status"] = "paid"  # mark paid for demo
        else:
            unmatched.append(txn)

    return matched, unmatched

# ---------------------------------------------------------------------------
# Forecasting & Working Capital
# ---------------------------------------------------------------------------

def forecast_cashflow(historical, days=30):
    """Simple moving-average forecast."""
    if not historical:
        return 0
    avg = statistics.mean(historical)
    # Slight seasonal uplift for month-end (common in India)
    return avg * days * 1.05

def estimate_working_capital(historical, current_cash=150000):
    """Estimate days of runway and recommended buffer."""
    if not historical:
        return {}
    avg_daily = statistics.mean(historical)
    volatility = statistics.stdev(historical) if len(historical) > 1 else 0
    daily_burn = abs(min(0, avg_daily)) or 5000  # assume some fixed costs

    runway_days = current_cash / daily_burn if daily_burn else 999
    recommended_buffer = volatility * 7  # 1-week volatility buffer

    return {
        "avg_daily_net": round(avg_daily),
        "runway_days": round(runway_days, 1),
        "recommended_buffer": round(recommended_buffer),
        "status": "Healthy" if runway_days > 45 else "Watch" if runway_days > 20 else "Critical"
    }

# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("  UPI Cashflow Reconciler — Indian MSME Demo")
    print("=" * 60)

    matched, unmatched = reconcile_upi(sample_upi_transactions, sample_invoices)

    print(f"\nMatched payments: {len(matched)}")
    for m in matched:
        print(f"  ✓ ₹{m['txn']['amount']:,} → {m['invoice']['id']} ({m['txn']['date']})")

    print(f"\nUnmatched payments: {len(unmatched)}")
    for u in unmatched:
        print(f"  ? ₹{u['amount']:,} from {u['vpa']} on {u['date']}")

    projected = forecast_cashflow(historical_daily_net, 30)
    wc = estimate_working_capital(historical_daily_net)

    print(f"\n30-day projected net cash flow: ₹{projected:,.0f}")
    print(f"Average daily net: ₹{wc['avg_daily_net']:,}")
    print(f"Cash runway: {wc['runway_days']} days  [{wc['status']}]")
    print(f"Recommended working capital buffer: ₹{wc['recommended_buffer']:,}")

    print("\n" + "=" * 60)
    print("Tip: Connect real UPI exports or bank statements for production use.")
    print("=" * 60)

if __name__ == "__main__":
    main()
