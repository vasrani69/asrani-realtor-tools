#!/usr/bin/env python3
"""Append a batch of send rows to the activity log in a single save.

Reads a JSON array of rows from stdin (or --file). Each row must be:
    [Date Sent, Listing Address, MLS #, Agent Name, Agent Email,
     Matching Buyers, Send Status, Notes]

Usage:
    python3 log_sends.py --log "<activity log path>" < batch.json
    python3 log_sends.py --log "<activity log path>" --file batch.json

Loads and appends to the existing workbook -- never recreates it. Run
init_log.py first if the log doesn't exist yet.
"""
import argparse
import json
import os
import sys

DEFAULT_LOG = "Reverse Prospecting Activity Log.xlsx"
SHEET = "Activity Log"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=DEFAULT_LOG)
    ap.add_argument("--file", default=None)
    args = ap.parse_args()

    raw = open(args.file).read() if args.file else sys.stdin.read()
    rows = json.loads(raw)
    if not isinstance(rows, list):
        print(json.dumps({"error": "expected a JSON array of rows"}))
        sys.exit(1)

    log_path = os.path.expanduser(args.log)
    from openpyxl import load_workbook
    wb = load_workbook(log_path)
    ws = wb[SHEET] if SHEET in wb.sheetnames else wb.active

    appended = 0
    for row in rows:
        ws.append(list(row))
        appended += 1
    wb.save(log_path)
    print(json.dumps({"appended": appended}))


if __name__ == "__main__":
    main()
