
import os
import numpy as np
import pandas as pd

# ==========================================
# 1. SETUP
# ==========================================

np.random.seed(42)

# Get the main project directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Create the raw data folder
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

os.makedirs(RAW_DIR, exist_ok=True)

print("Generating retail datasets...")

# ==========================================
# 2. CUSTOMERS DATASET
# ==========================================

customer_count = 500

segments = ["Consumer", "Corporate", "Small Business"]

regions = ["Northeast", "South", "Midwest", "West"]

customers = pd.DataFrame({
    "CustomerID": range(1, customer_count + 1),

    "CustomerName": [
        f"Customer {i}" for i in range(1, customer_count + 1)
    ],

    "Segment": np.random.choice(
        segments,
        customer_count,
        p=[0.55, 0.30, 0.15]
    ),

    "Region": np.random.choice(
        regions,
        customer_count
    ),

    "JoinDate": pd.to_datetime(
        np.random.choice(
            pd.date_range("2022-01-01", "2025-12-31"),
            customer_count
        )
    )
})

# ==========================================
# 3. PRODUCTS DATASET
# ==========================================

product_count = 100

categories = {
    "Technology": [
        "Laptop", "Monitor", "Keyboard", "Mouse", "Tablet"
    ],

    "Furniture": [
        "Desk", "Chair", "Bookshelf", "Cabinet", "Table"
    ],

    "Office Supplies": [
        "Notebook", "Pen Set", "Printer Paper",
        "Stapler", "Folders"
    ],

    "Accessories": [
        "Headphones", "Webcam", "USB Hub",
        "Laptop Stand", "Mouse Pad"
    ]
}

product_records = []

for product_id in range(1, product_count + 1):

    category = np.random.choice(list(categories.keys()))

    product_name = np.random.choice(categories[category])

    unit_price = round(
        np.random.uniform(15, 1500), 2
    )

    # Assign different cost structures by category
    cost_percentage = {
        "Technology": np.random.uniform(0.60, 0.82),
        "Furniture": np.random.uniform(0.40, 0.65),
        "Office Supplies": np.random.uniform(0.25, 0.50),
        "Accessories": np.random.uniform(0.30, 0.60)
    }

    unit_cost = round(
        unit_price * cost_percentage[category], 2
    )

    product_records.append({
        "ProductID": product_id,
        "ProductName": f"{product_name} {product_id}",
        "Category": category,
        "UnitPrice": unit_price,
        "UnitCost": unit_cost
    })

products = pd.DataFrame(product_records)

# ==========================================
# 4. ORDERS DATASET
# ==========================================

order_count = 5000

order_dates = pd.date_range(
    start="2024-01-01",
    end="2025-12-31",
    freq="D"
)

orders = pd.DataFrame({
    "OrderID": range(1, order_count + 1),

    "CustomerID": np.random.randint(
        1, customer_count + 1, order_count
    ),

    "OrderDate": np.random.choice(
        order_dates,
        order_count
    )
})

orders["OrderDate"] = pd.to_datetime(orders["OrderDate"])

# Attach customer region to each order
orders = orders.merge(
    customers[["CustomerID", "Region"]],
    on="CustomerID",
    how="left"
)

orders.rename(
    columns={"Region": "OrderRegion"},
    inplace=True
)

# ==========================================
# 5. ORDER DETAILS DATASET
# ==========================================

detail_records = []

detail_id = 1

for _, order in orders.iterrows():

    # Each order contains 1-5 product lines
    number_of_products = np.random.randint(1, 6)

    selected_products = products.sample(
        n=number_of_products
    )

    for _, product in selected_products.iterrows():

        quantity = np.random.randint(1, 6)

        discount_rate = np.random.choice(
            [0.00, 0.05, 0.10, 0.15, 0.20, 0.25],
            p=[0.35, 0.20, 0.20, 0.12, 0.08, 0.05]
        )

        detail_records.append({
            "OrderDetailID": detail_id,
            "OrderID": int(order["OrderID"]),
            "ProductID": int(product["ProductID"]),
            "Quantity": quantity,
            "UnitPrice": float(product["UnitPrice"]),
            "UnitCost": float(product["UnitCost"]),
            "DiscountRate": float(discount_rate)
        })

        detail_id += 1

order_details = pd.DataFrame(detail_records)

# ==========================================
# 6. EXPORT CSV FILES
# ==========================================

customers.to_csv(
    os.path.join(RAW_DIR, "customers.csv"),
    index=False
)

products.to_csv(
    os.path.join(RAW_DIR, "products.csv"),
    index=False
)

orders.to_csv(
    os.path.join(RAW_DIR, "orders.csv"),
    index=False
)

order_details.to_csv(
    os.path.join(RAW_DIR, "order_details.csv"),
    index=False
)

# ==========================================
# 7. DISPLAY RESULTS
# ==========================================

print("\nDATASETS GENERATED SUCCESSFULLY!")

print(f"Customers: {len(customers):,}")
print(f"Products: {len(products):,}")
print(f"Orders: {len(orders):,}")
print(f"Order Details: {len(order_details):,}")

print("\nFiles saved to:")
print(RAW_DIR)

print("\nTotal original revenue: $",
      round(
          (order_details["Quantity"] *
           order_details["UnitPrice"]).sum(),
          2
      )
)
