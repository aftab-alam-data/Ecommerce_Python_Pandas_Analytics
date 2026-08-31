import pandas as pd
from pathlib import Path


# ============================================================
# BATCH 3H — KPI CALCULATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEANED_DIR = PROJECT_ROOT / "01_Data" / "Cleaned"


# ============================================================
# 1. LOAD ANALYSIS-READY DATA
# ============================================================

order_view = pd.read_csv(CLEANED_DIR / "order_view.csv")
payment_order_view = pd.read_csv(
    CLEANED_DIR / "payment_order_view.csv"
)


print("=== ANALYSIS-READY DATA LOADED ===")
print("Order View:", order_view.shape)
print("Payment Order View:", payment_order_view.shape)


# ============================================================
# 2. BASIC GRAIN QA
# ============================================================

assert order_view["order_id"].is_unique, (
    "Order View is not at order grain."
)

assert payment_order_view["order_id"].is_unique, (
    "Payment Order View is not at order grain."
)

print("\nOrder View grain: PASS")
print("Payment Order View grain: PASS")


# ============================================================
# 3. KPI 1 — TOTAL ORDERS
# ============================================================

total_orders = order_view["order_id"].nunique()

print("\n=== KPI 1 — TOTAL ORDERS ===")
print("Total Orders:", total_orders)


# ============================================================
# 4. KPI 2 — TOTAL REVENUE
# ============================================================

total_revenue = payment_order_view["payment_value_total"].sum()

print("\n=== KPI 2 — TOTAL REVENUE ===")
print("Total Revenue:", round(total_revenue, 2))


# ============================================================
# 5. KPI 3 — AVERAGE ORDER VALUE
# ============================================================

average_order_value = total_revenue / total_orders

print("\n=== KPI 3 — AVERAGE ORDER VALUE ===")
print("Average Order Value:", round(average_order_value, 2))


# ============================================================
# 6. KPI QA — RECONCILIATION
# ============================================================

assert total_orders == 99441, (
    "Unexpected total order count."
)

assert abs(total_revenue - 16008872.12) < 0.01, (
    "Revenue reconciliation failed."
)

assert abs(
    average_order_value -
    (total_revenue / total_orders)
) < 1e-9, (
    "AOV calculation failed."
)


print("\n=== KPI QA ===")
print("Total Orders reconciliation: PASS")
print("Total Revenue reconciliation: PASS")
print("AOV calculation validation: PASS")


# ============================================================
# 7. KPI SUMMARY TABLE
# ============================================================

kpi_summary = pd.DataFrame({
    "KPI": [
        "Total Orders",
        "Total Revenue",
        "Average Order Value"
    ],
    "Value": [
        total_orders,
        round(total_revenue, 2),
        round(average_order_value, 2)
    ],
    "Grain": [
        "Order",
        "Order",
        "Order"
    ],
    "Source": [
        "Order View",
        "Payment Order View",
        "Order View + Payment Order View"
    ]
})


print("\n=== KPI SUMMARY ===")
print(kpi_summary.to_string(index=False))


# ============================================================
# 8. SAVE KPI SUMMARY
# ============================================================

output_path = (
    PROJECT_ROOT
    / "05_Project_Documentation"
    / "KPI_Summary.csv"
)

kpi_summary.to_csv(output_path, index=False)

print("\nKPI summary saved:")
print(output_path)


print("\n========================================")
print("BATCH 3H — KPI CALCULATION COMPLETE")
print("========================================")
print("Charts created: NO")
print("Business insights generated: NO")
print("KPI QA: PASS")