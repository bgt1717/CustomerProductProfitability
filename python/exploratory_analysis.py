
import os
import pyodbc
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from dotenv import load_dotenv


# =============================================
# 1. PROJECT CONFIGURATION
# =============================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_FOLDER = PROJECT_ROOT / "reports"

REPORTS_FOLDER.mkdir(exist_ok=True)

load_dotenv(PROJECT_ROOT / ".env")


# =============================================
# 2. SQL SERVER CONNECTION
# =============================================

SERVER = os.getenv("SQL_SERVER")
DATABASE = os.getenv("SQL_DATABASE")
DRIVER = os.getenv("SQL_DRIVER")
TRUSTED = os.getenv("SQL_TRUSTED_CONNECTION", "yes")

connection_string = (
    f"DRIVER={{{DRIVER}}};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    f"Trusted_Connection={TRUSTED};"
)


# =============================================
# 3. LOAD DATA FROM SQL SERVER
# =============================================

print("Connecting to SQL Server...")

connection = pyodbc.connect(connection_string)

query = """
SELECT *
FROM dbo.vw_Profitability;
"""

df = pd.read_sql_query(query, connection)

connection.close()

print("Data successfully retrieved!")
print(f"Total records: {len(df):,}")


# =============================================
# 4. EXPLORE THE DATASET
# =============================================

print("\n========== DATA OVERVIEW ==========")

print("\nFirst five records:")
print(df.head())

print("\nDataset information:")
print(df.info())

print("\nStatistical summary:")
print(df.describe())


# =============================================
# 5. DATA QUALITY CHECKS
# =============================================

print("\n========== DATA QUALITY ==========")

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate records:")
print(df.duplicated().sum())

print("\nUnique customers:")
print(df["CustomerID"].nunique())

print("\nUnique products:")
print(df["ProductID"].nunique())


# =============================================
# 6. CATEGORY PROFITABILITY
# =============================================

category_analysis = (
    df.groupby("Category")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalNetSales=("NetSales", "sum"),
        TotalCost=("TotalCost", "sum"),
        TotalProfit=("GrossProfit", "sum"),
        UnitsSold=("Quantity", "sum")
    )
    .reset_index()
)

category_analysis["ProfitMargin"] = (
    category_analysis["TotalProfit"]
    / category_analysis["TotalNetSales"]
)

category_analysis = category_analysis.sort_values(
    by="TotalProfit",
    ascending=False
)

print("\n========== CATEGORY PROFITABILITY ==========")
print(category_analysis)

category_analysis.to_csv(
    REPORTS_FOLDER / "category_analysis.csv",
    index=False
)


# =============================================
# 7. REGIONAL PROFITABILITY
# =============================================

regional_analysis = (
    df.groupby("CustomerRegion")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalNetSales=("NetSales", "sum"),
        TotalProfit=("GrossProfit", "sum"),
        TotalOrders=("OrderID", "nunique")
    )
    .reset_index()
)

regional_analysis["ProfitMargin"] = (
    regional_analysis["TotalProfit"]
    / regional_analysis["TotalNetSales"]
)

regional_analysis = regional_analysis.sort_values(
    by="TotalProfit",
    ascending=False
)

print("\n========== REGIONAL PROFITABILITY ==========")
print(regional_analysis)

regional_analysis.to_csv(
    REPORTS_FOLDER / "regional_analysis.csv",
    index=False
)


# =============================================
# 8. MONTHLY SALES TRENDS
# =============================================

df["OrderDate"] = pd.to_datetime(df["OrderDate"])

df["Month"] = df["OrderDate"].dt.to_period("M")

monthly_analysis = (
    df.groupby("Month")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalNetSales=("NetSales", "sum"),
        TotalProfit=("GrossProfit", "sum"),
        TotalOrders=("OrderID", "nunique")
    )
    .reset_index()
)

monthly_analysis["Month"] = (
    monthly_analysis["Month"].astype(str)
)

print("\n========== MONTHLY PERFORMANCE ==========")
print(monthly_analysis)

monthly_analysis.to_csv(
    REPORTS_FOLDER / "monthly_analysis.csv",
    index=False
)


# =============================================
# 9. DISCOUNT ANALYSIS
# =============================================

discount_analysis = (
    df.groupby("DiscountRate")
    .agg(
        TotalRevenue=("Revenue", "sum"),
        TotalNetSales=("NetSales", "sum"),
        TotalDiscounts=("DiscountAmount", "sum"),
        TotalProfit=("GrossProfit", "sum"),
        UnitsSold=("Quantity", "sum")
    )
    .reset_index()
)

discount_analysis["ProfitMargin"] = (
    discount_analysis["TotalProfit"]
    / discount_analysis["TotalNetSales"]
)

print("\n========== DISCOUNT ANALYSIS ==========")
print(discount_analysis)

discount_analysis.to_csv(
    REPORTS_FOLDER / "discount_analysis.csv",
    index=False
)


# =============================================
# 10. VISUALIZATION: PROFIT BY CATEGORY
# =============================================

plt.figure(figsize=(10, 6))

plt.bar(
    category_analysis["Category"],
    category_analysis["TotalProfit"]
)

plt.title("Gross Profit by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Gross Profit ($)")
plt.xticks(rotation=25)
plt.tight_layout()

plt.savefig(
    REPORTS_FOLDER / "profit_by_category.png",
    dpi=300
)

plt.close()


# =============================================
# 11. VISUALIZATION: MONTHLY SALES
# =============================================

plt.figure(figsize=(12, 6))

plt.plot(
    monthly_analysis["Month"],
    monthly_analysis["TotalNetSales"],
    marker="o"
)

plt.title("Monthly Net Sales Trend")
plt.xlabel("Month")
plt.ylabel("Net Sales ($)")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()

plt.savefig(
    REPORTS_FOLDER / "monthly_sales_trend.png",
    dpi=300
)

plt.close()


# =============================================
# 12. VISUALIZATION: REGIONAL PROFIT
# =============================================

plt.figure(figsize=(9, 6))

plt.bar(
    regional_analysis["CustomerRegion"],
    regional_analysis["TotalProfit"]
)

plt.title("Gross Profit by Region")
plt.xlabel("Region")
plt.ylabel("Gross Profit ($)")
plt.tight_layout()

plt.savefig(
    REPORTS_FOLDER / "profit_by_region.png",
    dpi=300
)

plt.close()


# =============================================
# 13. FINAL RESULTS
# =============================================

print("\n========== ANALYSIS COMPLETE ==========")

print(f"Reports saved to: {REPORTS_FOLDER}")

print("\nGenerated files:")
print("- category_analysis.csv")
print("- regional_analysis.csv")
print("- monthly_analysis.csv")
print("- discount_analysis.csv")
print("- profit_by_category.png")
print("- monthly_sales_trend.png")
print("- profit_by_region.png")
