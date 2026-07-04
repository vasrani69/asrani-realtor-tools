#!/usr/bin/env python3
"""Print a JSON list of agent emails to SKIP this run for a given listing,
under the "new + monthly refresh" volume policy.

An email is skipped if the activity log shows a successful send for this MLS #
within the cooldown window (default 28 days). Any matched agent NOT in the
returned list is either a brand-new match or due for their monthly refresh,
so they should be emailed this run.

Usage:
    python3 cooldown_skips.py --mls 22069896 --log "<activity log path>" \
        [--days 28] [--today 2026-07-04]

If the log file doesn't exist yet, prints [] (skip nobody -> email everyone).
"""
import argparse
import json
import os
import sys
from datetime import date, datetime, timedelta

DEFAULT_LOG = "Reverse Prospecting Activity Log.xlsx"
SHEET = "Activity Log"


def parse_date(v):
    if v is None:
        return None
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    s = str(v).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y/%m/%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mls", required=True)
    ap.add_argument("--days", type=int, default=28)
    ap.add_argument("--today", default=None)
    ap.add_argument("--log", default=DEFAULT_LOG)
    args = ap.parse_args()

    today = parse_date(args.today) or date.today()
    cutoff = today - timedelta(days=args.days)
    log_path = os.path.expanduser(args.log)

    try:
        from openpyxl import load_workbook
        wb = load_workbook(log_path, read_only=True, data_only=True)
    except FileNotFoundError:
        json.dump([], sys.stdout)
        print()
        return

    ws = wb[SHEET] if SHEET in wb.sheetnames else wb.active

    # Columns: Date Sent, Listing Address, MLS #, Agent Name, Agent Email,
    #          Matching Buyers, Send Status, Notes
    last = {}  # email -> most recent successful send date for this MLS
    target = str(args.mls).strip()
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or len(r) < 7:
            continue
        d, _addr, mls, _name, email, _buyers, status = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
        if str(mls).strip() != target:
            continue
        if not (status and str(status).strip().lower().startswith("sent")):
            continue
        dt = parse_date(d)
        if not email or dt is None:
            continue
        e = str(email).strip().lower()
        if e not in last or dt > last[e]:
            last[e] = dt

    skip = sorted(e for e, dt in last.items() if dt > cutoff)
    json.dump(skip, sys.stdout)
    print()


if __name__ == "__main__":
    main()
