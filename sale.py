import json
import os
from datetime import datetime
from openpyxl import Workbook

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOTAL_SALES_DIR = os.path.join(BASE_DIR, "total_sales")
EXCEL_OUTPUT_PATH = os.path.join(TOTAL_SALES_DIR, "daily_sales.xlsx")


def read_all_daily_sales():
    daily_totals = {}

    try:
        files = [f for f in os.listdir(TOTAL_SALES_DIR) if f.endswith(".json")]
        if not files:
            print("No sales data files found.")
            return
    except FileNotFoundError:
        print("Sales directory not found.")
        return

    for filename in sorted(files):
        file_path = os.path.join(TOTAL_SALES_DIR, filename)
        print(f"Processing file: {file_path}")

        try:
            with open(file_path, "r") as f:
                sales_data = json.load(f)
        except json.JSONDecodeError:
            print(f"Skipping {filename}: Invalid JSON format.")
            continue

        if not sales_data:
            print(f"Skipping {filename}: File is empty.")
            continue

        for entry in sales_data:
            timestamp = entry.get("timestamp")
            amount = entry.get("amount", 0)

            if timestamp:
                try:
                    date = timestamp.split(" ")[0]  # "2025-05-20 11:22:41" -> "2025-05-20"
                except Exception:
                    continue
                daily_totals[date] = daily_totals.get(date, 0) + amount

    # Create Excel workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Daily Sales"

    # Header
    ws.append(["Date", "Total Sales (Rs.)"])

    # Data rows
    for date, total in sorted(daily_totals.items()):
        ws.append([date, round(total, 2)])
        print(f"Total sale of {date} = Rs. {total:.2f}")

    # Save Excel file
    wb.save(EXCEL_OUTPUT_PATH)
    print(f"Excel file saved to: {EXCEL_OUTPUT_PATH}")


if __name__ == "__main__":
    read_all_daily_sales()
