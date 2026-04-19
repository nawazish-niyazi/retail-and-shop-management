import tkinter as tk
from tkinter import ttk, messagebox
from database import get_db_connection
from utils import PRIMARY_COLOR, TEXT_COLOR, BG_COLOR, SUBTITLE_FONT, NORMAL_FONT, SUCCESS_COLOR, DANGER_COLOR
import datetime
import sqlite3

class ReportsManager:
    def __init__(self, parent_frame):
        self.frame = parent_frame
        self.frame.configure(bg=BG_COLOR)
        
        # Main Notebook for different reports
        nb = ttk.Notebook(self.frame)
        nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        inventory_tab = tk.Frame(nb, bg=BG_COLOR)
        sales_tab = tk.Frame(nb, bg=BG_COLOR)
        
        nb.add(inventory_tab, text="📦 Inventory Audit")
        nb.add(sales_tab, text="📈 Sales Overview")
        
        # --- Inventory Audit Tab ---
        tk.Label(inventory_tab, text="Stock Levels", font=SUBTITLE_FONT, bg=BG_COLOR).pack(pady=10)
        
        low_stock_frame = tk.Frame(inventory_tab, bg=BG_COLOR)
        low_stock_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        cols = ("ID", "Name", "Category", "Current Stock")
        self.stock_tree = ttk.Treeview(low_stock_frame, columns=cols, show="headings")
        for col in cols:
            self.stock_tree.heading(col, text=col)
        self.stock_tree.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(inventory_tab, text="Refresh Inventory", command=self.fetch_inventory).pack(pady=10)
        
        # --- Sales Overview Tab ---
        # Summary Row
        summary_panel = tk.Frame(sales_tab, bg=BG_COLOR)
        summary_panel.pack(fill=tk.X, padx=20, pady=20)
        
        self.today_sales_label = tk.Label(summary_panel, text="Today: ₹ 0.00", font=NORMAL_FONT, bg="#FFFFFF", padx=20, pady=10, relief=tk.RIDGE)
        self.today_sales_label.pack(side=tk.LEFT, padx=10)
        
        self.monthly_sales_label = tk.Label(summary_panel, text="This Month: ₹ 0.00", font=NORMAL_FONT, bg="#FFFFFF", padx=20, pady=10, relief=tk.RIDGE)
        self.monthly_sales_label.pack(side=tk.LEFT, padx=10)
        
        self.total_sales_label = tk.Label(summary_panel, text="Total Revenue: ₹ 0.00", font=NORMAL_FONT, bg="#FFFFFF", padx=20, pady=10, relief=tk.RIDGE)
        self.total_sales_label.pack(side=tk.LEFT, padx=10)
        
        # Bill List
        tk.Label(sales_tab, text="Recent Transactions", font=SUBTITLE_FONT, bg=BG_COLOR).pack(pady=10)
        cols_bills = ("Bill ID", "Customer ID", "Total", "Discount %", "Final", "Date")
        self.bill_tree = ttk.Treeview(sales_tab, columns=cols_bills, show="headings")
        for col in cols_bills:
            self.bill_tree.heading(col, text=col)
        self.bill_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        ttk.Button(sales_tab, text="Refresh Sales Reports", command=self.fetch_sales).pack(pady=10)
        
        self.fetch_inventory()
        self.fetch_sales()

    def fetch_inventory(self):
        conn = get_db_connection()
        if not conn: return
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT product_id, name, category, stock FROM products WHERE stock < 10")
            for item in self.stock_tree.get_children(): self.stock_tree.delete(item)
            for row in cursor.fetchall():
                self.stock_tree.insert("", tk.END, values=(row['product_id'], row['name'], row['category'], row['stock']))
        finally:
            conn.close()

    def fetch_sales(self):
        conn = get_db_connection()
        if not conn: return
        try:
            cursor = conn.cursor()
            
            # 1. Total Cumulative Sales
            cursor.execute("SELECT SUM(final_amount) as total FROM bills")
            res_total = cursor.fetchone()
            total = res_total['total'] if res_total and res_total['total'] else 0.0
            self.total_sales_label.config(text=f"Total Revenue: ₹ {total:,.2f}")
            
            # 2. Today's Sales
            today = datetime.date.today().isoformat()
            # SQLite DATE(date) works fine for TIMESTAMP format
            cursor.execute("SELECT SUM(final_amount) as day_total FROM bills WHERE DATE(date) = ?", (today,))
            res_day = cursor.fetchone()
            day_total = res_day['day_total'] if res_day and res_day['day_total'] else 0.0
            self.today_sales_label.config(text=f"Today: ₹ {day_total:,.2f}")
            
            # 3. Monthly Sales
            month = datetime.date.today().strftime("%Y-%m")
            cursor.execute("SELECT SUM(final_amount) as month_total FROM bills WHERE date LIKE ?", (f"{month}%",))
            res_month = cursor.fetchone()
            month_total = res_month['month_total'] if res_month and res_month['month_total'] else 0.0
            self.monthly_sales_label.config(text=f"This Month: ₹ {month_total:,.2f}")
            
            # 4. Transactions List
            for item in self.bill_tree.get_children(): self.bill_tree.delete(item)
            cursor.execute("SELECT * FROM bills ORDER BY date DESC LIMIT 50")
            for row in cursor.fetchall():
                self.bill_tree.insert("", tk.END, values=(row['bill_id'], row['customer_id'], row['total_amount'], row['discount'], row['final_amount'], row['date']))
                
        finally:
            conn.close()

