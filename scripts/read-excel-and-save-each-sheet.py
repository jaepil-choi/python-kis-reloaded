import openpyxl
import pandas as pd
import csv
import os
import sys
import re
import difflib

# Set stdout encoding to utf-8 for console output if needed
sys.stdout.reconfigure(encoding='utf-8')

# Define the path to the Excel file
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
excel_file_path = os.path.join(base_dir, 'docs', 'references', '한국투자증권_오픈API_전체문서_20251125_030000.xlsx')
output_dir = os.path.join(base_dir, 'docs', 'references', 'parsed_sheets')

# Clean up previous output directory if needed, or just overwrite
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

print(f"Reading file: {excel_file_path}")

try:
    # 1. Load the "API 목록" sheet using pandas to get the folder structure
    print("Loading 'API 목록' sheet for folder mapping...")
    try:
        df_master = pd.read_excel(excel_file_path, sheet_name='API 목록')
        # Create a dictionary mapping API Name -> Menu Location
        # Strip whitespace just in case
        df_master['API 명'] = df_master['API 명'].astype(str).str.strip()
        df_master['메뉴 위치'] = df_master['메뉴 위치'].astype(str).str.strip()
        
        # Filter out any rows where API Name might be nan/empty
        df_master = df_master[df_master['API 명'] != 'nan']
        
        api_to_folder = dict(zip(df_master['API 명'], df_master['메뉴 위치']))
        api_names = list(api_to_folder.keys()) # For fuzzy matching
        print(f"Loaded {len(api_to_folder)} mappings from 'API 목록'.")
        
    except Exception as e:
        print(f"Warning: Could not load 'API 목록' sheet with pandas: {e}")
        print("Will save all sheets to root of output directory.")
        api_to_folder = {}
        api_names = []

    # 2. Load the workbook using openpyxl for processing all sheets
    # data_only=True gets the values instead of formulas
    print("Loading workbook with openpyxl...")
    wb = openpyxl.load_workbook(excel_file_path, read_only=True, data_only=True)
    
    print("Processing sheets...")
    for sheet_name in wb.sheetnames:
        clean_sheet_name = sheet_name.strip()
        
        # Determine folder name
        folder_name = api_to_folder.get(clean_sheet_name)
        
        # Fuzzy matching if exact match fails
        if not folder_name and clean_sheet_name != 'API 목록' and api_names:
            matches = difflib.get_close_matches(clean_sheet_name, api_names, n=1, cutoff=0.6)
            if matches:
                best_match = matches[0]
                folder_name = api_to_folder.get(best_match)
                print(f"  [Fuzzy Match] '{clean_sheet_name}' matched with '{best_match}' -> {folder_name}")
        
        if folder_name:
            # Sanitize folder name
            safe_folder_name = "".join([c for c in folder_name if c.isalnum() or c in (' ', '_', '-', '(', ')', '.', '[', ']')]).strip()
            target_dir = os.path.join(output_dir, safe_folder_name)
        else:
            # If not in map (e.g. 'API 목록' itself), put in 'Common' or root
            if clean_sheet_name == 'API 목록':
                target_dir = os.path.join(output_dir, 'Common')
            else:
                target_dir = os.path.join(output_dir, 'Uncategorized')
        
        if not os.path.exists(target_dir):
            os.makedirs(target_dir)

        # Create a safe filename
        safe_name = "".join([c for c in clean_sheet_name if c.isalnum() or c in (' ', '_', '-', '(', ')', '.')]).strip()
        csv_filename = f"{safe_name}.csv"
        csv_path = os.path.join(target_dir, csv_filename)
        
        ws = wb[sheet_name]
        
        # Use utf-8-sig for better compatibility with Excel/Editors for Korean text
        with open(csv_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.writer(csvfile)
            for row in ws.iter_rows(values_only=True):
                # Convert None to empty string and other types to string
                cleaned_row = [str(cell) if cell is not None else "" for cell in row]
                # Write row if it contains any data
                if any(cleaned_row):
                    writer.writerow(cleaned_row)
        
        print(f"  -> Saved '{sheet_name}' to {target_dir}")

except Exception as e:
    print(f"Error processing Excel file: {e}")
