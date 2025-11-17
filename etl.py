"""
ETL script for the Maven Fuzzy Factory e‑commerce dataset.

This script reads the raw CSV files distributed with the Maven Fuzzy Factory
project, performs light cleaning (namely parsing `created_at` columns as
proper datetime types) and loads the cleaned data into a SQLite database.

Usage:

    python etl.py --input-dir /path/to/csvs --output-db maven_fuzzy_factory.db

The CSV directory should contain the following files:

    - website_sessions.csv
    - website_pageviews.csv
    - orders.csv
    - order_items.csv
    - products.csv
    - order_item_refunds.csv

If you change the location of these files, pass their directory via
`--input-dir`.

The resulting database will contain a table for each CSV, with column names
matching those of the CSV files. Datetime columns are stored as ISO8601
strings.

"""

import argparse
import os
import sqlite3
from typing import Dict, Optional

import pandas as pd


def load_csv(path: str, parse_dates: Optional[list] = None) -> pd.DataFrame:
    """Load a CSV file into a DataFrame, optionally parsing date columns.

    Args:
        path: Path to the CSV file.
        parse_dates: List of column names to parse as dates.

    Returns:
        A pandas DataFrame containing the CSV data.
    """
    return pd.read_csv(path, parse_dates=parse_dates)


def clean_dataframes(dfs: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    """Perform light cleaning on the dataset.

    Currently this function ensures that the `created_at` columns are in
    datetime format. Additional cleaning steps can be added here.

    Args:
        dfs: A dictionary mapping table names to DataFrames.

    Returns:
        The cleaned DataFrames.
    """
    for table, df in dfs.items():
        if 'created_at' in df.columns:
            # Ensure the created_at column is a datetime. If it's already
            # parsed during read_csv, this call is a no‑op.
            df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')
    return dfs


def populate_sqlite(dfs: Dict[str, pd.DataFrame], db_path: str):
    """Populate a SQLite database with the provided DataFrames.

    Args:
        dfs: A dictionary mapping table names to DataFrames.
        db_path: Path to the SQLite database to create or overwrite.
    """
    # Remove existing DB to avoid append/duplication
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    try:
        for table, df in dfs.items():
            df.to_sql(table, conn, index=False)
        conn.commit()
    finally:
        conn.close()


def main(input_dir: str, output_db: str):
    # Map of CSV filenames to table names
    csv_mapping = {
        'website_sessions.csv': 'website_sessions',
        'website_pageviews.csv': 'website_pageviews',
        'orders.csv': 'orders',
        'order_items.csv': 'order_items',
        'products.csv': 'products',
        'order_item_refunds.csv': 'order_item_refunds',
    }

    # Load each CSV into a DataFrame
    dfs: Dict[str, pd.DataFrame] = {}
    for filename, table in csv_mapping.items():
        path = os.path.join(input_dir, filename)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Expected CSV not found: {path}")
        # Only parse dates for known tables with created_at
        parse_dates = ['created_at'] if filename in {
            'website_sessions.csv',
            'website_pageviews.csv',
            'orders.csv',
        } else None
        dfs[table] = load_csv(path, parse_dates=parse_dates)

    # Clean the DataFrames
    dfs = clean_dataframes(dfs)

    # Populate the SQLite database
    populate_sqlite(dfs, output_db)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Load Maven Fuzzy Factory CSVs into SQLite DB.')
    parser.add_argument('--input-dir', type=str, required=True, help='Directory containing the raw CSV files.')
    parser.add_argument('--output-db', type=str, default='maven_fuzzy_factory.db', help='Name of the SQLite database to create.')
    args = parser.parse_args()
    main(args.input_dir, args.output_db)