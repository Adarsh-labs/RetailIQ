
import pandas as pd
from pathlib import Path

# ==================================================
# 1. PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw"

# ==================================================
# 2. LOAD DATA
# ==================================================

orders = pd.read_csv(DATA_PATH / "orders.csv")

orders["order_date"] = pd.to_datetime(orders["order_date"])

print("\n========== RETAILIQ RFM ANALYSIS ==========\n")
print("Note: Analysis is based on synthetic demonstration data.")

# ==================================================
# 3. SET ANALYSIS DATE
# ==================================================

# One day after the latest order date
analysis_date = orders["order_date"].max() + pd.Timedelta(days=1)

print(f"Analysis Date: {analysis_date.date()}")

# ==================================================
# 4. CALCULATE RFM METRICS
# ==================================================

rfm = (
    orders.groupby("customer_id")
    .agg(
        recency=("order_date", lambda x:
                 (analysis_date - x.max()).days),

        frequency=("order_id", "nunique"),

        monetary=("total_amount", "sum")
    )
    .reset_index()
)

print("\n1. RFM METRICS")
print("--------------------------------")
print(rfm.head(10).to_string(index=False))

# ==================================================
# 5. ASSIGN RFM SCORES
# ==================================================

# Recency: Lower days = Better score
rfm["R_score"] = pd.qcut(
    rfm["recency"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

# Frequency: Higher orders = Better score
rfm["F_score"] = pd.qcut(
    rfm["frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Monetary: Higher spending = Better score
rfm["M_score"] = pd.qcut(
    rfm["monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Combined RFM score
rfm["RFM_score"] = (
    rfm["R_score"].astype(str)
    + rfm["F_score"].astype(str)
    + rfm["M_score"].astype(str)
)

# ==================================================
# 6. CUSTOMER SEGMENTATION
# ==================================================


def assign_segment(row):

    r = row["R_score"]
    f = row["F_score"]
    m = row["M_score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    elif r <= 2 and f >= 3:
        return "At Risk"

    elif f >= 4:
        return "Loyal Customers"

    elif r >= 4 and f >= 2:
        return "Potential Loyalists"

    elif r <= 2:
        return "Needs Attention"

    else:
        return "Regular Customers"


rfm["customer_segment"] = rfm.apply(
    assign_segment,
    axis=1
)

# ==================================================
# 7. SEGMENT SUMMARY
# ==================================================

segment_summary = (
    rfm.groupby("customer_segment", observed=True)
    .agg(
        total_customers=("customer_id", "count"),
        total_spending=("monetary", "sum")
    )
    .sort_values("total_customers", ascending=False)
)

print("\n2. CUSTOMER SEGMENT SUMMARY")
print("--------------------------------")
print(segment_summary.to_string())

# ==================================================
# 8. TOP 10 CUSTOMERS
# ==================================================

top_customers = rfm.sort_values(
    ["R_score", "F_score", "M_score"],
    ascending=False
).head(10)

print("\n3. TOP 10 RFM CUSTOMERS")
print("--------------------------------")

print(
    top_customers[
        [
            "customer_id",
            "recency",
            "frequency",
            "monetary",
            "RFM_score",
            "customer_segment"
        ]
    ].to_string(index=False)
)

# ==================================================
# 9. SAVE RFM RESULTS
# ==================================================

OUTPUT_PATH = PROJECT_ROOT / "data" / "processed"
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

rfm.to_csv(
    OUTPUT_PATH / "customer_rfm.csv",
    index=False
)

print("\nRFM results saved to data/processed/customer_rfm.csv")

print("\n========== RFM ANALYSIS COMPLETED ==========\n")
