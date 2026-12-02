
import os
import pyodbc
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv

# --------------------------------------------------
# 1. Set up project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA = PROJECT_ROOT / "data" / "raw"

# Load environment variables from the project root
load_dotenv(PROJECT_ROOT / ".env")

# --------------------------------------------------
# 2. Read SQL Server configuration
# --------------------------------------------------

SERVER = os.getenv("SQL_SERVER")
DATABASE = os.getenv("SQL_DATABASE")
DRIVER = os.getenv("SQL_DRIVER")
TRUSTED = os.getenv("SQL_TRUSTED_CONNECTION", "yes")

if not all([SERVER, DATABASE, DRIVER]):
    raise ValueError("Missing SQL Server settings in your .env file.")

connection_string = (
    f"DRIVER={{{DRIVER}}};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    f"Trusted_Connection={TRUSTED};"
)

# --------------------------------------------------
# 3. Read CSV files
# --------------------------------------------------

print("Reading CSV files...")

customers = pd.read_csv(RAW_DATA / "customers.csv")
products = pd.read_csv(RAW_DATA / "products.csv")
orders = pd.read_csv(RAW_DATA / "orders.csv")
order_details = pd.read_csv(RAW_DATA / "order_details.csv")

# Convert date columns to Python dates
customers["JoinDate"] = pd.to_datetime(
    customers["JoinDate"]
).dt.date

orders["OrderDate"] = pd.to_datetime(
    orders["OrderDate"]
).dt.date

print("CSV files loaded successfully.")

# --------------------------------------------------
# 4. Prepare data for SQL Server
# --------------------------------------------------

def prepare_rows(dataframe):
    """Convert Pandas values into Python values for SQL Server."""

    rows = []

    for row in dataframe.itertuples(index=False, name=None):
        converted_row = []

        for value in row:

            if pd.isna(value):
                converted_row.append(None)

            elif isinstance(value, pd.Timestamp):
                converted_row.append(value.date())

            elif hasattr(value, "item"):
                converted_row.append(value.item())

            else:
                converted_row.append(value)

        rows.append(tuple(converted_row))

    return rows

# --------------------------------------------------
# 5. SQL INSERT statements
# --------------------------------------------------

insert_statements = {
    "Customers": """
        INSERT INTO dbo.Customers
        (CustomerID, CustomerName, Segment, Region, JoinDate)
        VALUES (?, ?, ?, ?, ?)
    """,

    "Products": """
        INSERT INTO dbo.Products
        (ProductID, ProductName, Category, UnitPrice, UnitCost)
        VALUES (?, ?, ?, ?, ?)
    """,

    "Orders": """
        INSERT INTO dbo.Orders
        (OrderID, CustomerID, OrderDate, OrderRegion)
        VALUES (?, ?, ?, ?)
    """,

    "OrderDetails": """
        INSERT INTO dbo.OrderDetails
        (OrderDetailID, OrderID, ProductID, Quantity,
         UnitPrice, UnitCost, DiscountRate)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
}

# --------------------------------------------------
# 6. Connect and load data
# --------------------------------------------------

try:
    print("Connecting to SQL Server...")

    connection = pyodbc.connect(connection_string)
    cursor = connection.cursor()

    print("Connected successfully!")

    # Prevent accidental duplicate imports.
    # All four tables must be empty before loading.
    tables = ["Customers", "Products", "Orders", "OrderDetails"]

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM dbo.{table}")

        if cursor.fetchone()[0] > 0:
            raise RuntimeError(
                f"dbo.{table} already contains data. "
                "Import stopped to prevent duplicate records."
            )

    # Prepare data in foreign-key order
    datasets = [
        ("Customers", customers),
        ("Products", products),
        ("Orders", orders),
        ("OrderDetails", order_details)
    ]

    # Load each table
    for table_name, dataframe in datasets:

        print(f"Loading {table_name}...")

        rows = prepare_rows(dataframe)

        cursor.fast_executemany = True

        cursor.executemany(
            insert_statements[table_name],
            rows
        )

        print(f"Inserted {len(rows):,} rows into {table_name}.")

    # Commit all four imports together
    connection.commit()

    print("\nAll data imported successfully!")

except Exception as error:

    if "connection" in locals():
        connection.rollback()

    print("\nData import failed.")
    print(error)

    raise

finally:

    if "connection" in locals():
        connection.close()
        print("SQL Server connection closed.")