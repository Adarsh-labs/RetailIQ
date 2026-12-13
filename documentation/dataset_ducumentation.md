

\# RetailIQ Dataset Documentation



\## 1. Dataset Overview



RetailIQ will initially use synthetic demonstration

data to develop and test its analytics modules.



The datasets do not represent actual business

transactions.



\## 2. Dataset Files



\### A. products.csv




### A. products.csv

| Column | Description |

|---|---|

| product_id | Unique product identifier |

| product_name | Name of the product |

| category | Product category |

| unit | Selling measurement unit |

| unit_quantity | Quantity represented by one selling unit |

| price | Selling price per defined unit |

| cost_price | Cost per defined unit |

| stock_quantity | Available stock in the defined unit |

| reorder_level | Minimum stock threshold in the defined unit |




\### B. customers.csv



| Column | Description |

|---|---|

| customer\_id | Unique customer identifier |

| customer\_name | Customer name |

| city | Customer city |

| registration\_date | Customer registration date |



\### C. orders.csv



| Column | Description |

|---|---|

| order\_id | Unique order identifier |

| customer\_id | Customer identifier |

| order\_date | Date of the order |

| total\_amount | Total order value |



\### D. order\_items.csv



| Column | Description |

|---|---|

| order\_item\_id | Unique order item identifier |

| order\_id | Associated order identifier |

| product\_id | Purchased product identifier |

| quantity | Quantity purchased |

| unit\_price | Selling price per unit |



\## 3. Dataset Relationships



\- customers.customer\_id connects to orders.customer\_id.

\- orders.order\_id connects to order\_items.order\_id.

\- products.product\_id connects to order\_items.product\_id.



\## 4. Dataset Usage



\- Sales Analytics: orders and order\_items.

\- Demand Forecasting: historical daily product quantities.

\- Inventory Analytics: products and inventory movements.

\- Customer Analytics: customers, orders and order\_items.



\## 5. Data Quality Rules



\- IDs must be unique in their respective primary datasets.

\- Foreign keys must reference existing records.

\- Quantities and prices must be valid positive values.

\- Dates must use a consistent format.

\- Order totals must agree with their order items.

\- Product prices and cost prices must be defined per selling unit.

\- Stock quantity and reorder level must use the same unit.

\- Order item quantities represent the number of selling units purchased.



\## 6. Data Limitations



All initial transaction records are synthetic.

Forecasting results are experimental and must not

be interpreted as actual business predictions.



