# Mihrimah's module: exports all main shop data into a single formatted Excel report
import os

import pandas as pd
from openpyxl.styles import PatternFill

from src.orders import list_orders
from src.sales import sales_totals
from src.stock import low_stock_products, stock_status


def export_to_excel(path="exports/shop_report.xlsx"):
    # Pull the full stock status table once since we need it both to write the sheet and to check row colors
    stock = stock_status()

    # Map each Excel tab (sheet) name to the pandas DataFrame we want to put inside it
    sheets = {
        "Stock": stock,
        "Low stock": low_stock_products(),
        "Monthly sales": sales_totals("M"),
        "Orders": list_orders(),
    }

    # Create the "exports" folder if it doesn't exist yet so saving the file won't fail
    os.makedirs(os.path.dirname(path), exist_ok=True)

    # Open an Excel file writer using openpyxl so we can write multiple sheets and style them
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # Write each DataFrame to its own sheet without the pandas row index numbers (index=False)
        for name, table in sheets.items():
            table.to_excel(writer, sheet_name=name, index=False)

        # Create a light orange fill style to highlight products that are low or out of stock
        orange = PatternFill(start_color="FDE68A", end_color="FDE68A", fill_type="solid")
        stock_sheet = writer.sheets["Stock"]

        # Loop through each product's status and color the entire row if it is not "ok"
        for i, status in enumerate(stock["status"]):
            if status != "ok":
                # Add 2 to index 'i': Excel rows start at 1 (not 0), and row 1 is taken by the column headers
                for cell in stock_sheet[i + 2]:
                    cell.fill = orange

        # Auto-fit column widths across all sheets so no text or numbers get cut off as "###"
        for sheet in writer.sheets.values():
            for column in sheet.columns:
                # Find the longest value in this column (including the header) and add +2 for breathing room
                width = max(len(str(cell.value)) for cell in column) + 2
                sheet.column_dimensions[column[0].column_letter].width = width

    # Return the saved file path so the caller knows where the report was created
    return path 