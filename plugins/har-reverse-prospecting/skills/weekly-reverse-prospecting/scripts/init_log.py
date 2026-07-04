#!/usr/bin/env python3
"""Create an empty Reverse Prospecting activity log workbook with headers.

Usage:
    python3 init_log.py --log "<activity log path>"

Won't overwrite an existing file. Creates parent folders as needed.
"""
import argparse
import os

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

HEADERS = [
    "Date Sent", "Listing Address", "MLS #", "Agent Name",
    "Agent Email", "Matching Buyers", "Send Status", "Notes",
]
WIDTHS = [12, 34, 12, 24, 34, 16, 12, 44]
SHEET = "Activity Log"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True)
    args = ap.parse_args()

    log_path = os.path.expanduser(args.log)
    if os.path.exists(log_path):
        print(f"Log already exists, leaving it untouched: {log_path}")
        return

    parent = os.path.dirname(os.path.abspath(log_path))
    os.makedirs(parent, exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = SHEET
    ws.append(HEADERS)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for i, width in enumerate(WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
    ws.freeze_panes = "A2"
    wb.save(log_path)
    print(f"Created activity log: {log_path}")


if __name__ == "__main__":
    main()
