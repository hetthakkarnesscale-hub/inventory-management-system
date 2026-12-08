# Inventory Management System

A custom Inventory Management application developed using the **Frappe Framework v16** and Python.

## Project Overview

The Inventory Management System helps businesses manage items, warehouses, stock receipts, stock issues, stock transfers and inventory balances.

## Features

- **Item Management:** Create and manage inventory items.
- **Warehouse Management:** Maintain multiple warehouses.
- **Stock Receipt:** Record incoming stock.
- **Stock Issue:** Record outgoing stock with stock availability validation.
- **Stock Transfer:** Transfer inventory between warehouses.
- **Stock Ledger:** Maintain a record of stock movements.
- **Stock Balance Report:** View current stock balances by item and warehouse.
- **Dashboard:** Number Cards and visual charts for inventory monitoring.

## Technology Stack

- Frappe Framework v16
- Python
- JavaScript
- MariaDB
- HTML / CSS
- Frappe Desk and Workspace

## Installation Instructions

### Prerequisites

- Ubuntu Linux
- Python and Node.js versions compatible with Frappe v16
- MariaDB
- Redis
- Frappe Bench installed and configured

### 1. Clone the repository

```bash
cd ~/frappe-bench/apps
git clone https://github.com/het2821/inventory-management-system.git inventory_management
```

### 2. Install the application

```bash
cd ~/frappe-bench
bench --site your-site-name install-app inventory_management
```

Replace `your-site-name` with your actual Frappe site name.

### 3. Run database migrations

```bash
bench --site your-site-name migrate
```

### 4. Clear cache

```bash
bench --site your-site-name clear-cache
```

### 5. Start the development server

```bash
bench start
```

Open your Frappe site in your browser and access the Inventory Management workspace.

> Note: These instructions assume that a compatible Frappe v16 Bench environment and target site have already been installed and configured.

## Application Screenshots

Screenshots will be available in the `docs/screenshots/` directory.

## Main Modules

1. Item
2. Warehouse
3. Stock Receipt
4. Stock Issue
5. Stock Transfer
6. Stock Ledger Entry

## Reports

- Stock Balance Report
- Stock Ledger Report

## Dashboard

- Total Items
- Total Warehouses
- Total Stock Receipts
- Total Stock Issues
- Current Stock
- Stock by Warehouse
- Stock Movement Over Time
- Item-wise Stock

## Developer

Het Thakkar

## License

See [license.txt](license.txt).

