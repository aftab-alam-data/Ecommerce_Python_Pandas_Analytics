import os
import pandas as pd
import matplotlib.pyplot as plt


# ============================================================
# BATCH 3I — CHARTS + BUSINESS INSIGHTS
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CLEANED_DIR = os.path.join(BASE_DIR, "01_Data", "Cleaned")
VIZ_DIR = os.path.join(BASE_DIR, "04_Visualizations")
DOC_DIR = os.path.join(BASE_DIR, "05_Project_Documentation")

os.makedirs(VIZ_DIR, exist_ok=True)
os.makedirs(DOC_DIR, exist_ok=True)


# ============================================================
# 1. LOAD ANALYSIS-READY DATA
# ============================================================

ORDER_PATH = os.path.join(CLEANED_DIR, "order_view.csv")

orders = pd.read_csv(ORDER_PATH)

print("=== BATCH 3I — DATA LOADED ===")
print("Order View:", orders.shape)
print("Columns:", len(orders.columns))


# ============================================================
# 2. TYPE CONVERSION
# ============================================================

orders["order_purchase_timestamp"] = pd.to_datetime(
    orders["order_purchase_timestamp"],
    errors="coerce"
)

orders["order_delivered_customer_date"] = pd.to_datetime(
    orders["order_delivered_customer_date"],
    errors="coerce"
)

orders["order_estimated_delivery_date"] = pd.to_datetime(
    orders["order_estimated_delivery_date"],
    errors="coerce"
)

orders["payment_value_total"] = pd.to_numeric(
    orders["payment_value_total"],
    errors="coerce"
)


# ============================================================
# 3. BASIC DATA QA
# ============================================================

assert orders["order_id"].notna().all(), "order_id contains missing values."

assert orders["order_id"].is_unique, (
    "Order View grain failed: duplicate order_id values."
)

missing_payment_orders = orders["payment_value_total"].isna().sum()

print("Orders with missing payment:", missing_payment_orders)

assert missing_payment_orders <= 1, (
    "Unexpected number of orders with missing payment."
)

print("Order ID uniqueness: PASS")
print("Revenue completeness: PASS")


# ============================================================
# 4. MONTHLY ORDERS
# ============================================================

orders["order_month"] = (
    orders["order_purchase_timestamp"]
    .dt.to_period("M")
    .astype(str)
)

monthly = (
    orders
    .groupby("order_month", as_index=False)
    .agg(
        total_orders=("order_id", "nunique"),
        total_revenue=("payment_value_total", "sum")
    )
)

monthly["average_order_value"] = (
    monthly["total_revenue"] / monthly["total_orders"]
)

monthly = monthly.sort_values("order_month")


# ============================================================
# 5. MONTHLY ORDERS CHART
# ============================================================

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["order_month"],
    monthly["total_orders"],
    marker="o"
)

plt.title("Monthly Order Volume")
plt.xlabel("Month")
plt.ylabel("Orders")
plt.xticks(rotation=45)
plt.tight_layout()

orders_chart = os.path.join(
    VIZ_DIR,
    "monthly_order_volume.png"
)

plt.savefig(orders_chart, dpi=150)
plt.close()

print("Chart saved:", orders_chart)


# ============================================================
# 6. MONTHLY REVENUE CHART
# ============================================================

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["order_month"],
    monthly["total_revenue"],
    marker="o"
)

plt.title("Monthly Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=45)
plt.tight_layout()

revenue_chart = os.path.join(
    VIZ_DIR,
    "monthly_revenue.png"
)

plt.savefig(revenue_chart, dpi=150)
plt.close()

print("Chart saved:", revenue_chart)


# ============================================================
# 7. MONTHLY AOV CHART
# ============================================================

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["order_month"],
    monthly["average_order_value"],
    marker="o"
)

plt.title("Monthly Average Order Value")
plt.xlabel("Month")
plt.ylabel("Average Order Value")
plt.xticks(rotation=45)
plt.tight_layout()

aov_chart = os.path.join(
    VIZ_DIR,
    "monthly_average_order_value.png"
)

plt.savefig(aov_chart, dpi=150)
plt.close()

print("Chart saved:", aov_chart)


# ============================================================
# 8. TOP CUSTOMER STATES
# ============================================================

state_orders = (
    orders
    .groupby("customer_state", as_index=False)
    .agg(
        total_orders=("order_id", "nunique"),
        total_revenue=("payment_value_total", "sum")
    )
    .sort_values("total_orders", ascending=False)
)

top_states = state_orders.head(10).sort_values(
    "total_orders",
    ascending=True
)


# ============================================================
# 9. TOP STATES CHART
# ============================================================

plt.figure(figsize=(10, 6))

plt.barh(
    top_states["customer_state"],
    top_states["total_orders"]
)

plt.title("Top 10 Customer States by Orders")
plt.xlabel("Orders")
plt.ylabel("State")

plt.tight_layout()

states_chart = os.path.join(
    VIZ_DIR,
    "top_10_customer_states.png"
)

plt.savefig(states_chart, dpi=150)
plt.close()

print("Chart saved:", states_chart)


# ============================================================
# 10. ORDER STATUS DISTRIBUTION
# ============================================================

status_summary = (
    orders
    .groupby("order_status", as_index=False)
    .agg(
        total_orders=("order_id", "nunique")
    )
    .sort_values("total_orders", ascending=False)
)

status_summary["percentage"] = (
    status_summary["total_orders"]
    / status_summary["total_orders"].sum()
    * 100
)


# ============================================================
# 11. ORDER STATUS CHART
# ============================================================

plt.figure(figsize=(10, 6))

plt.bar(
    status_summary["order_status"],
    status_summary["total_orders"]
)

plt.title("Order Status Distribution")
plt.xlabel("Order Status")
plt.ylabel("Orders")
plt.xticks(rotation=45)

plt.tight_layout()

status_chart = os.path.join(
    VIZ_DIR,
    "order_status_distribution.png"
)

plt.savefig(status_chart, dpi=150)
plt.close()

print("Chart saved:", status_chart)


# ============================================================
# 12. DELIVERY PERFORMANCE
# ============================================================

delivered = orders[
    orders["order_delivered_customer_date"].notna()
    &
    orders["order_estimated_delivery_date"].notna()
].copy()

if len(delivered) > 0:

    delivered["delivery_variance_days"] = (
        delivered["order_delivered_customer_date"]
        - delivered["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400

    delivered["delivery_performance"] = "On / Early"

    delivered.loc[
        delivered["delivery_variance_days"] > 0,
        "delivery_performance"
    ] = "Late"

    delivery_summary = (
        delivered
        .groupby("delivery_performance", as_index=False)
        .agg(
            total_orders=("order_id", "nunique")
        )
    )

    delivery_summary["percentage"] = (
        delivery_summary["total_orders"]
        / delivery_summary["total_orders"].sum()
        * 100
    )

    late_orders = int(
        (delivered["delivery_variance_days"] > 0).sum()
    )

    early_on_time_orders = int(
        (delivered["delivery_variance_days"] <= 0).sum()
    )

    late_percentage = (
        late_orders / len(delivered) * 100
    )

    average_delivery_variance = (
        delivered["delivery_variance_days"].mean()
    )

else:

    delivery_summary = pd.DataFrame(
        columns=[
            "delivery_performance",
            "total_orders",
            "percentage"
        ]
    )

    late_orders = 0
    early_on_time_orders = 0
    late_percentage = 0
    average_delivery_variance = 0


# ============================================================
# 13. DELIVERY PERFORMANCE CHART
# ============================================================

if not delivery_summary.empty:

    plt.figure(figsize=(8, 6))

    plt.bar(
        delivery_summary["delivery_performance"],
        delivery_summary["total_orders"]
    )

    plt.title("Delivery Performance")
    plt.xlabel("Performance")
    plt.ylabel("Orders")

    plt.tight_layout()

    delivery_chart = os.path.join(
        VIZ_DIR,
        "delivery_performance.png"
    )

    plt.savefig(delivery_chart, dpi=150)
    plt.close()

    print("Chart saved:", delivery_chart)


# ============================================================
# 14. KEY BUSINESS METRICS
# ============================================================

total_orders = int(orders["order_id"].nunique())

total_revenue = float(
    orders["payment_value_total"].sum()
)

average_order_value = (
    total_revenue / total_orders
)

top_state = state_orders.iloc[0]["customer_state"]
top_state_orders = int(
    state_orders.iloc[0]["total_orders"]
)

top_state_revenue = float(
    state_orders.iloc[0]["total_revenue"]
)

top_state_order_share = (
    top_state_orders / total_orders * 100
)

delivered_orders = int(
    (orders["order_status"] == "delivered").sum()
)

delivered_percentage = (
    delivered_orders / total_orders * 100
)


# ============================================================
# 15. MONTHLY GROWTH
# ============================================================

if len(monthly) >= 2:

    first_month_orders = float(
        monthly.iloc[0]["total_orders"]
    )

    last_month_orders = float(
        monthly.iloc[-1]["total_orders"]
    )

    if first_month_orders > 0:
        order_growth = (
            (last_month_orders - first_month_orders)
            / first_month_orders
            * 100
        )
    else:
        order_growth = 0

    first_month_revenue = float(
        monthly.iloc[0]["total_revenue"]
    )

    last_month_revenue = float(
        monthly.iloc[-1]["total_revenue"]
    )

    if first_month_revenue > 0:
        revenue_growth = (
            (last_month_revenue - first_month_revenue)
            / first_month_revenue
            * 100
        )
    else:
        revenue_growth = 0

else:

    order_growth = 0
    revenue_growth = 0


# ============================================================
# 16. BUSINESS INSIGHTS
# ============================================================

insights = []

insights.append(
    f"1. The dataset contains {total_orders:,} unique orders "
    f"with total revenue of {total_revenue:,.2f}."
)

insights.append(
    f"2. Average Order Value is {average_order_value:,.2f}, "
    f"calculated as total revenue divided by unique orders."
)

insights.append(
    f"3. The highest-order customer state is {top_state}, "
    f"with {top_state_orders:,} orders "
    f"({top_state_order_share:.2f}% of all orders)."
)

insights.append(
    f"4. {delivered_orders:,} orders have a delivered status, "
    f"representing {delivered_percentage:.2f}% of all orders."
)

if len(monthly) >= 2:

    insights.append(
        f"5. Comparing the first and last available months, "
        f"order volume changed by {order_growth:.2f}%."
    )

    insights.append(
        f"6. Comparing the first and last available months, "
        f"revenue changed by {revenue_growth:.2f}%."
    )

if len(delivered) > 0:

    insights.append(
        f"7. Among orders with both actual and estimated delivery "
        f"dates, {late_percentage:.2f}% were delivered after "
        f"the estimated date."
    )

    insights.append(
        f"8. Average delivery variance versus the estimated date "
        f"was {average_delivery_variance:.2f} days."
    )


# ============================================================
# 17. SAVE ANALYSIS TABLES
# ============================================================

monthly_path = os.path.join(
    DOC_DIR,
    "Monthly_KPI_Analysis.csv"
)

monthly.to_csv(
    monthly_path,
    index=False
)

state_path = os.path.join(
    DOC_DIR,
    "State_Order_Analysis.csv"
)

state_orders.to_csv(
    state_path,
    index=False
)

status_path = os.path.join(
    DOC_DIR,
    "Order_Status_Analysis.csv"
)

status_summary.to_csv(
    status_path,
    index=False
)

delivery_path = os.path.join(
    DOC_DIR,
    "Delivery_Performance_Analysis.csv"
)

delivery_summary.to_csv(
    delivery_path,
    index=False
)


# ============================================================
# 18. SAVE BUSINESS INSIGHTS
# ============================================================

insights_path = os.path.join(
    DOC_DIR,
    "Business_Insights.txt"
)

with open(
    insights_path,
    "w",
    encoding="utf-8"
) as f:

    f.write("ECOMMERCE PYTHON/PANDAS ANALYSIS\n")
    f.write("BATCH 3I — BUSINESS INSIGHTS\n")
    f.write("=" * 60 + "\n\n")

    for insight in insights:
        f.write(insight + "\n\n")


# ============================================================
# 19. FINAL QA
# ============================================================

assert total_orders == 99441, (
    f"Unexpected total orders: {total_orders}"
)

assert abs(
    total_revenue - 16008872.12
) < 0.01, (
    f"Unexpected total revenue: {total_revenue}"
)

assert average_order_value > 0, (
    "AOV validation failed."
)

assert len(monthly) > 0, (
    "Monthly analysis is empty."
)

assert len(state_orders) > 0, (
    "State analysis is empty."
)

assert len(status_summary) > 0, (
    "Status analysis is empty."
)

print()
print("=== BUSINESS INSIGHTS ===")

for insight in insights:
    print(insight)

print()
print("=== BATCH 3I QA ===")
print("Total Orders validation: PASS")
print("Total Revenue validation: PASS")
print("AOV validation: PASS")
print("Monthly analysis: PASS")
print("State analysis: PASS")
print("Order status analysis: PASS")
print("Charts generation: PASS")
print("Business insights generation: PASS")

print()
print("=== OUTPUT FILES ===")

print("Charts folder:")
print(VIZ_DIR)

print()
print("Documentation files:")
print(monthly_path)
print(state_path)
print(status_path)
print(delivery_path)
print(insights_path)

print()
print("=" * 50)
print("BATCH 3I — CHARTS & BUSINESS INSIGHTS COMPLETE")
print("=" * 50)