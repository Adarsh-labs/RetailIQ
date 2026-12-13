
import pandas as pd
from pathlib import Path

# Project directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "raw"

# Load products dataset
products = pd.read_csv(DATA_PATH / "products.csv")

# 1. Display first five rows
print("\n--- First Five Products ---")
print(products.head())

# 2. Display dataset dimensions
print("\n--- Dataset Shape ---")
print(products.shape)

# 3. Display column information
print("\n--- Dataset Information ---")
products.info()

# 4. Statistical summary
print("\n--- Statistical Summary ---")
print(products.describe())

# 5. Check missing values
print("\n--- Missing Values ---")
print(products.isnull().sum())

# 6. Check duplicate records
print("\n--- Duplicate Records ---")
print(products.duplicated().sum())
