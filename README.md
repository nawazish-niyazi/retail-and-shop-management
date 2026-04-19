# 🛒 Retail & Shop Management System (POS) 🏷️

[![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python&logoColor=white)](https://python.org)
[![SQLite](https://img.shields.io/badge/SQLite-Database-lightgrey?logo=sqlite&logoColor=white)](https://sqlite.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

A premium, full-featured Point of Sale (POS) and Inventory Management System built for small to medium-sized retail businesses. Featuring a modern UI, portable SQLite database, automated stock tracking, and professional PDF invoice generation.


## 📊 Database Design (ERD)
The system uses a local SQLite database for maximum portability:

```mermaid
erDiagram
    USERS {
        int user_id PK
        string username
        string password
        string role
    }
    PRODUCTS {
        int product_id PK
        string name
        string category
        real price
        int stock
        string barcode UK
    }
    CUSTOMERS {
        int customer_id PK
        string name
        string phone UK
        string email
    }
    BILLS {
        int bill_id PK
        int customer_id FK
        real total_amount
        real discount
        real final_amount
        timestamp date
    }
    BILL_ITEMS {
        int item_id PK
        int bill_id FK
        int product_id FK
        int quantity
        real price
    }

    CUSTOMERS ||--o{ BILLS : places
    BILLS ||--|{ BILL_ITEMS : contains
    PRODUCTS ||--o{ BILL_ITEMS : included_in
```

## 🔄 System Data Flow (DFD)

```mermaid
graph TD
    User((User/Admin)) -->|Login Credentials| Auth[Authentication Module]
    Auth -->|Access Granted| Dashboard[Dashboard]
    
    Dashboard -->|Select Module| Modules{Modules}
    
    Modules -->|CRUD Details| Products[Product Mgmt]
    Products <-->|Read/Write| DB[(SQLite Database)]
    
    Modules -->|Sale Entry| POS[Billing/POS Screen]
    POS -->|Lookup| DB
    POS -->|Generate Bill| DB
    POS -->|Reduce Stock| DB
    POS -->|Save Record| DB
    POS -->|Generate PDF| PDF{Invoice PDF}
    
    Modules -->|Fetch Sales| Reports[Sales & Analytics]
    Reports <-->|Read| DB
```

## 🚀 Key Features
- **Secure Login**: Role-based access (Admin/User).
- **Portable DB**: Uses SQLite, no MySQL setup required.
- **Product Management**: Add, Update, Delete, and Search products with Barcode support.
- **Customer Management**: Maintain customer details easily.
- **Billing System**: Pro-style POS with Cart logic, automatic stock deduction, and discount system.
- **Inventory Audit**: Track low-stock items automatically.
- **Sales Reports**: Get Daily, Monthly, and Total Revenue analytics instantly.
- **One-Click Setup**: Automated setup script for dependencies and environment.

## 🚀 Setup Instructions
The project is now portable. You only need to run the automated script:

1. **One-Click Launch**:
   - Double-click `setup_and_run.bat`.
   - The script will automatically:
     - Check for Python.
     - Create a virtual environment (venv).
     - Install all required libraries (`reportlab`, `Pillow`, etc.).
     - Initialize the database.
     - Launch the application.

## 🔐 Default Credentials
- **Username**: `admin`
- **Password**: `admin123`

## 📂 Project Structure
- `main.py`: Entry point & Dashboard.
- `database.py`: Handles SQLite setup/connection.
- `config.py`: Local database configuration.
- `auth.py`: Login screen logic.
- `billing.py`: The core POS billing module.
- `product_mgr.py`: Inventory CRUD.
- `customer_mgr.py`: Customer CRM.
- `report.py`: Sales & Inventory analytics.
- `utils.py`: Themes and helper functions.
- `setup_and_run.bat`: Automation script for easy launch.
