RetailIQ - Inventory Management Dashboard Update

WHAT CHANGED
- Replaced dashboard/views/inventory.py with an interactive inventory workspace.
- Added Record a Sale and Record a Purchase forms.
- Sales create an order and order items, then decrease stock through inventory_movements.
- Purchases increase stock through inventory_movements.
- Added recent inventory movement history.
- Added stock register, low-stock watchlist and stock/category charts.
- Updated dashboard-facing wording to use "demonstration data" rather than "synthetic" and removed the inaccurate "real-time" claim from the overview.

HOW TO APPLY
1. Back up D:\RetailIQ\dashboard.
2. Extract this ZIP.
3. Copy the included dashboard folder into D:\RetailIQ, replacing the existing dashboard folder.
4. Keep the existing src\database\inventory.py and data\database\retailiq.db files. Do not rebuild/reset the database.
5. Activate the virtual environment and run:
   python -m streamlit run dashboard/app.py

HOW TO TEST
1. Open Inventory Management.
2. In Record a Purchase, choose a product and enter a small quantity (e.g. 1), then submit.
3. Confirm stock increases and a purchase movement appears in Recent inventory movements.
4. In Record a Sale, choose a customer and product, enter quantity 1, then submit.
5. Confirm an order is created, stock decreases and the sale appears in movement history.

IMPORTANT
- Test with small quantities and demonstration records only.
- A sale is saved as an order with line items and stock movement in a single database transaction.
- Purchases are saved as inventory movements.
- The database is not reset by this update.
- The UI says "demonstration data"; project documentation should still accurately describe the data's origin.
