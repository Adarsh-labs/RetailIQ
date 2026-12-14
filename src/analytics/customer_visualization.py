
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "processed"
OUTPUT_PATH = PROJECT_ROOT / "reports"

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. LOAD RFM DATA
# ==========================================

rfm = pd.read_csv(DATA_PATH / "customer_rfm.csv")

print("\n========== CUSTOMER VISUALIZATION ==========\n")

# ==========================================
# 3. CUSTOMER SEGMENT DISTRIBUTION
# ==========================================

segment_counts = (
    rfm["customer_segment"]
    .value_counts()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))

bars = plt.bar(
    segment_counts.index,
    segment_counts.values
)

plt.title("Customer Segment Distribution", fontsize=16)
plt.xlabel("Customer Segment")
plt.ylabel("Number of Customers")

plt.xticks(rotation=25, ha="right")

# Display customer counts
for bar in bars:
    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height,
        f"{int(height)}",
        ha="center",
        va="bottom"
    )

plt.tight_layout()

# Save chart
plt.savefig(
    OUTPUT_PATH / "customer_segment_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Customer segment chart generated successfully!")



# ==========================================
# 4. REVENUE BY CUSTOMER SEGMENT
# ==========================================

segment_revenue = (
    rfm.groupby("customer_segment")["monetary"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))

bars = plt.bar(
    segment_revenue.index,
    segment_revenue.values
)

plt.title("Revenue by Customer Segment", fontsize=16)
plt.xlabel("Customer Segment")
plt.ylabel("Revenue (Rs.)")

plt.xticks(rotation=25, ha="right")

# Display revenue labels
for bar in bars:
    height = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height,
        f"Rs. {height:,.0f}",
        ha="center",
        va="bottom"
    )

plt.tight_layout()

plt.savefig(
    OUTPUT_PATH / "segment_revenue.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Segment revenue chart generated successfully!")



# ==========================================
# 5. CUSTOMER SPENDING DISTRIBUTION
# ==========================================

plt.figure(figsize=(10, 6))

plt.hist(
    rfm["monetary"],
    bins=15,
    edgecolor="black"
)

plt.title("Customer Spending Distribution", fontsize=16)
plt.xlabel("Total Customer Spending (Rs.)")
plt.ylabel("Number of Customers")

plt.tight_layout()

plt.savefig(
    OUTPUT_PATH / "customer_spending_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Customer spending distribution chart generated successfully!")
