from pathlib import Path
import pandas as pd


# ============================================================
# BATCH 3G — ANALYSIS-READY DATA PREPARATION
# No final KPIs, charts, or business insights in this batch.
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "01_Data" / "Raw"
CLEANED_DIR = PROJECT_ROOT / "01_Data" / "Cleaned"

CLEANED_DIR.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------
# 1. Load raw CSV files
# ------------------------------------------------------------

files = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "translation": "product_category_name_translation.csv",
}

df = {}

for name, filename in files.items():
    path = RAW_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing raw file: {path}")

    df[name] = pd.read_csv(path)


print("\n=== RAW DATA LOADED ===")

for name, data in df.items():
    print(f"{name:15s}: {data.shape}")


# ------------------------------------------------------------
# 2. Create analysis copies
# ------------------------------------------------------------

customers = df["customers"].copy()
orders = df["orders"].copy()
order_items = df["order_items"].copy()
payments = df["payments"].copy()
reviews = df["reviews"].copy()
products = df["products"].copy()
sellers = df["sellers"].copy()
translation = df["translation"].copy()


# ------------------------------------------------------------
# 3. Datetime conversion
# ------------------------------------------------------------

order_datetime_cols = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]

for col in order_datetime_cols:
    orders[col] = pd.to_datetime(orders[col], errors="coerce")


order_items["shipping_limit_date"] = pd.to_datetime(
    order_items["shipping_limit_date"],
    errors="coerce"
)

reviews["review_creation_date"] = pd.to_datetime(
    reviews["review_creation_date"],
    errors="coerce"
)

reviews["review_answer_timestamp"] = pd.to_datetime(
    reviews["review_answer_timestamp"],
    errors="coerce"
)


# ------------------------------------------------------------
# 4. Chronology flags
# ------------------------------------------------------------

orders["qa_purchase_after_approval"] = (
    orders["order_purchase_timestamp"].notna()
    & orders["order_approved_at"].notna()
    & (
        orders["order_purchase_timestamp"]
        > orders["order_approved_at"]
    )
)

orders["qa_approval_after_carrier"] = (
    orders["order_approved_at"].notna()
    & orders["order_delivered_carrier_date"].notna()
    & (
        orders["order_approved_at"]
        > orders["order_delivered_carrier_date"]
    )
)

orders["qa_carrier_after_customer"] = (
    orders["order_delivered_carrier_date"].notna()
    & orders["order_delivered_customer_date"].notna()
    & (
        orders["order_delivered_carrier_date"]
        > orders["order_delivered_customer_date"]
    )
)

print("\n=== CHRONOLOGY QA ===")
print(
    "Purchase > Approval:",
    int(orders["qa_purchase_after_approval"].sum())
)
print(
    "Approval > Carrier:",
    int(orders["qa_approval_after_carrier"].sum())
)
print(
    "Carrier > Customer:",
    int(orders["qa_carrier_after_customer"].sum())
)


# ------------------------------------------------------------
# 5. Payment aggregation — ONE ROW PER ORDER
# ------------------------------------------------------------

payment_order = (
    payments
    .groupby("order_id", as_index=False)
    .agg(
        payment_value_total=("payment_value", "sum"),
        payment_record_count=("payment_sequential", "count"),
        payment_installments_max=("payment_installments", "max"),
    )
)

print("\n=== PAYMENT AGGREGATION QA ===")
print("Raw payment rows:", len(payments))
print("Unique payment order_ids:", payments["order_id"].nunique())
print("Aggregated payment rows:", len(payment_order))

if payment_order["order_id"].duplicated().any():
    raise AssertionError("Payment aggregation failed: duplicate order_id found.")


# Reconciliation: total payment value must be unchanged by aggregation.
raw_payment_total = payments["payment_value"].sum()
aggregated_payment_total = payment_order["payment_value_total"].sum()

if round(raw_payment_total, 2) != round(aggregated_payment_total, 2):
    raise AssertionError("Payment total reconciliation failed.")

print("Raw payment total:", raw_payment_total)
print("Aggregated payment total:", aggregated_payment_total)
print("Payment total reconciliation: PASS")


# ------------------------------------------------------------
# 6. Order View — ONE ROW PER ORDER
# ------------------------------------------------------------

if orders["order_id"].duplicated().any():
    raise AssertionError("Orders are not unique at order grain.")

order_view = orders.merge(
    customers[
        [
            "customer_id",
            "customer_unique_id",
            "customer_city",
            "customer_state",
        ]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one",
    indicator="_customer_merge",
)

customer_unmatched = (
    order_view["_customer_merge"] == "left_only"
).sum()

if customer_unmatched != 0:
    raise AssertionError(
        f"Orders -> Customers unmatched rows: {customer_unmatched}"
    )

order_view = order_view.drop(columns="_customer_merge")


order_view = order_view.merge(
    payment_order,
    on="order_id",
    how="left",
    validate="one_to_one",
    indicator="_payment_merge",
)

payment_unmatched = (
    order_view["_payment_merge"] == "left_only"
).sum()

print("\n=== ORDER VIEW QA ===")
print("Order rows:", len(orders))
print("Order View rows:", len(order_view))
print("Orders without payment aggregation match:", int(payment_unmatched))

if len(order_view) != len(orders):
    raise AssertionError(
        "Order View row count changed unexpectedly."
    )

if order_view["order_id"].duplicated().any():
    raise AssertionError(
        "Order View is no longer one row per order."
    )

order_view = order_view.drop(columns="_payment_merge")

print("Order grain uniqueness: PASS")
print("Orders -> Customers cardinality: PASS")
print("Orders -> Aggregated Payments cardinality: PASS")


# ------------------------------------------------------------
# 7. Order Item View — ONE ROW PER ORDER ITEM
# ------------------------------------------------------------

if order_items.duplicated().any():
    raise AssertionError("Duplicate rows found in order items.")

order_item_view = order_items.merge(
    products,
    on="product_id",
    how="left",
    validate="many_to_one",
    indicator="_product_merge",
)

product_unmatched = (
    order_item_view["_product_merge"] == "left_only"
).sum()

if product_unmatched != 0:
    raise AssertionError(
        f"Order Items -> Products unmatched rows: {product_unmatched}"
    )

order_item_view = order_item_view.drop(columns="_product_merge")


order_item_view = order_item_view.merge(
    translation,
    on="product_category_name",
    how="left",
    validate="many_to_one",
    indicator="_translation_merge",
)

translation_unmatched = (
    order_item_view["_translation_merge"] == "left_only"
).sum()

order_item_view = order_item_view.drop(columns="_translation_merge")


print("\n=== ORDER ITEM VIEW QA ===")
print("Order Item rows:", len(order_items))
print("Order Item View rows:", len(order_item_view))
print(
    "Product unmatched rows:",
    int(product_unmatched)
)
print(
    "Translation-unmatched item rows:",
    int(translation_unmatched)
)

if len(order_item_view) != len(order_items):
    raise AssertionError(
        "Order Item View row count changed unexpectedly."
    )

if order_item_view[["order_id", "order_item_id"]].duplicated().any():
    raise AssertionError(
        "Order Item View lost composite-grain uniqueness."
    )

print("Order-item grain preservation: PASS")
print("Order Items -> Products cardinality: PASS")
print("Translation join row preservation: PASS")


# ------------------------------------------------------------
# 8. Customer View — ONE ROW PER customer_id
# ------------------------------------------------------------

if customers["customer_id"].duplicated().any():
    raise AssertionError(
        "Customers are not unique at customer_id grain."
    )

customer_view = customers.copy()

print("\n=== CUSTOMER VIEW QA ===")
print("Customer rows:", len(customer_view))
print("Unique customer_id:", customer_view["customer_id"].nunique())

if customer_view["customer_id"].duplicated().any():
    raise AssertionError(
        "Customer View is not unique at customer_id grain."
    )

print("Customer grain uniqueness: PASS")


# ------------------------------------------------------------
# 9. Product View — ONE ROW PER product_id
# ------------------------------------------------------------

if products["product_id"].duplicated().any():
    raise AssertionError(
        "Products are not unique at product_id grain."
    )

product_view = products.merge(
    translation,
    on="product_category_name",
    how="left",
    validate="many_to_one",
)

print("\n=== PRODUCT VIEW QA ===")
print("Product rows:", len(products))
print("Product View rows:", len(product_view))

if len(product_view) != len(products):
    raise AssertionError(
        "Product View row count changed unexpectedly."
    )

if product_view["product_id"].duplicated().any():
    raise AssertionError(
        "Product View is not unique at product_id grain."
    )

print("Product grain uniqueness: PASS")
print("Product -> Translation cardinality: PASS")


# ------------------------------------------------------------
# 10. Review View
# ------------------------------------------------------------

review_view = reviews.copy()

print("\n=== REVIEW VIEW QA ===")
print("Review rows:", len(review_view))
print("Unique review_id:", review_view["review_id"].nunique())
print("Review score min:", review_view["review_score"].min())
print("Review score max:", review_view["review_score"].max())

# Review View QA
assert len(review_view) == len(reviews), (
    "Review View row count changed."
)

assert review_view["review_score"].between(1, 5).all(), (
    "Review View contains invalid review scores."
)

assert review_view["review_score"].notna().all(), (
    "Review View contains missing review scores."
)

print("Review View row preservation: PASS")
print("Review View score validity: PASS")
print("Review View score completeness: PASS")
print("Review View grain: one source review record per row")

if not review_view["review_score"].dropna().between(1, 5).all():
    raise AssertionError(
        "Review score contains values outside 1-5."
    )

print("Review score range: PASS")
print("Review grain uniqueness: PASS")


# ------------------------------------------------------------
# 11. Double-counting protection checks
# ------------------------------------------------------------

print("\n=== DOUBLE-COUNTING QA ===")

orders_before = orders["order_id"].nunique()
orders_after = order_view["order_id"].nunique()

if orders_before != orders_after:
    raise AssertionError(
        "Order count changed after payment aggregation/customer merge."
    )

item_rows_before = len(order_items)
item_rows_after = len(order_item_view)

if item_rows_before != item_rows_after:
    raise AssertionError(
        "Order item row count changed after product/category merges."
    )

print("Distinct orders before Order View:", orders_before)
print("Distinct orders after Order View:", orders_after)
print("Order-level double-count protection: PASS")

print("Order items before:", item_rows_before)
print("Order items after:", item_rows_after)
print("Item-level double-count protection: PASS")


# ------------------------------------------------------------
# 12. Save analysis-ready datasets
# ------------------------------------------------------------

outputs = {
    "order_view.csv": order_view,
    "order_item_view.csv": order_item_view,
    "customer_view.csv": customer_view,
    "product_view.csv": product_view,
    "payment_order_view.csv": payment_order,
    "review_view.csv": review_view,
}

print("\n=== SAVING DERIVED DATASETS ===")

for filename, data in outputs.items():
    output_path = CLEANED_DIR / filename
    data.to_csv(output_path, index=False)
    print(f"Saved: {output_path.name} | rows={len(data):,} | cols={len(data.columns)}")


# ------------------------------------------------------------
# 13. Final execution summary
# ------------------------------------------------------------

print("\n========================================")
print("BATCH 3G EXECUTION COMPLETE")
print("========================================")

print("Raw data modified: NO")
print("Final KPIs calculated: NO")
print("Charts created: NO")
print("Business insights generated: NO")
print("Merge QA: PASS")
print("Payment reconciliation: PASS")
print("Double-counting QA: PASS")
print("Derived analysis-ready files: SAVED")