# SE307-16 Small-Shop Inventory and Sales Dashboard

A full-stack Flask and SQLite web application designed to help small retail shops manage inventory levels, record daily sales, forecast future product demand, visualize performance, and coordinate supplier restocking orders from a single dashboard.

## Team Members

| Name | Student ID | GitHub | Module |
| :--- | :--- | :--- | :--- |
| Mihrimah İlkim Beyhan | 240201022 | [@ilkhanre6](https://github.com/ilkhanre6) | Inventory & Stock (`feature/stock`) |
| Selinay Yaylı | 230201003 | [@selinayyayli](https://github.com/selinayyayli) | Sales & Forecasting (`feature/sales-forecast`) |
| Meryem Azra Nurdağ | 240201033 | [@meryemazranurdag](https://github.com/meryemazranurdag) | Suppliers, Orders & App Core (`feature/orders`) |

## Key Features

- **Inventory Management:** Manage product categories, unit costs, selling prices, stock quantities, and low-stock threshold alerts.
- **Sales Tracking & Forecasting:** Record sales transactions, summarize daily, weekly, and monthly revenue, and generate demand forecasts using moving averages and linear regression.
- **Dashboard Charts & Excel Export:** Visualize sales and stock trends with `matplotlib` charts and export reports to Excel (`.xlsx`) using `openpyxl`.
- **Supplier & Order Management:** Track suppliers with lead times, create and update restocking orders, automatically replenish stock upon delivery, and suggest orders based on low stock and demand forecasts.

## Tech Stack

- **Backend:** Python 3.11+, Flask, SQLite
- **Data & Analytics:** pandas, scikit-learn, matplotlib, openpyxl, Jupyter
- **Testing:** pytest

## Database Schema

The SQLite database (`data/shop.db`) is initialized from `schema.sql` with six relational tables:

- `categories` and `products` for catalog and stock tracking
- `sales` and `forecasts` for transaction history and demand predictions
- `suppliers` and `orders` for procurement and delivery status tracking

## Getting Started

### 1. Clone the Repository

```bash
git clone [https://github.com/ilkhanre6/Small-Shop-Inventory-and-Sales-Dashboard.git](https://github.com/ilkhanre6/Small-Shop-Inventory-and-Sales-Dashboard.git)
cd Small-Shop-Inventory-and-Sales-Dashboard
