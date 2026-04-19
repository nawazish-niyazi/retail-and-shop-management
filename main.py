import tkinter as tk
from tkinter import ttk, messagebox
from auth import LoginWindow
from product_mgr import ProductManager
from customer_mgr import CustomerManager
from billing import BillingSystem
from report import ReportsManager
from database import initialize_database
from utils import PRIMARY_COLOR, TEXT_COLOR, BG_COLOR, TITLE_FONT, NORMAL_FONT, SMALL_FONT, ACCENT_COLOR, center_window, apply_custom_style

class ShopManagementApp:
    def __init__(self, root, user):
        self.root = root
        self.user = user  # Logged in user info
        self.root.title(f"🚀 Retail Shop Management System - (Admin Access)")
        self.root.geometry("1300x800")
        self.root.configure(bg=BG_COLOR)
        
        center_window(self.root, 1300, 800)
        apply_custom_style()
        
        self.current_window = None
        self.create_dashboard()

    def create_dashboard(self):
        # Header
        header = tk.Frame(self.root, bg=PRIMARY_COLOR, height=70)
        header.pack(side=tk.TOP, fill=tk.X)
        
        tk.Label(header, text="🛒 RETAIL MANAGEMENT SYSTEM", font=("Segoe UI", 18, "bold"), fg=TEXT_COLOR, bg=PRIMARY_COLOR, padx=20).pack(side=tk.LEFT)
        
        # User Info & Logout
        user_frame = tk.Frame(header, bg=PRIMARY_COLOR)
        user_frame.pack(side=tk.RIGHT, padx=20)
        
        tk.Label(user_frame, text=f"👤 {self.user['username']} ({self.user['role']})", fg=TEXT_COLOR, bg=PRIMARY_COLOR, font=NORMAL_FONT).pack(side=tk.LEFT, padx=10)
        logout_btn = tk.Button(user_frame, text="LOGOUT", font=SMALL_FONT, bg="#E74C3C", fg="white", bd=0, padx=15, pady=5, command=self.logout)
        logout_btn.pack(side=tk.LEFT)

        # Sidebar Navigation
        sidebar = tk.Frame(self.root, bg="#34495E", width=250)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)
        
        nav_buttons = [
            ("POS BILLING", "💳", self.show_billing),
            ("PRODUCTS", "📦", self.show_products),
            ("CUSTOMERS", "👤", self.show_customers),
            ("SALES REPORTS", "📈", self.show_reports),
            ("INVENTORY", "📂", self.show_inventory),
        ]
        
        for text, icon, cmd in nav_buttons:
            btn = tk.Button(sidebar, text=f"{icon}  {text}", font=("Segoe UI", 13, "bold"), bg="#34495E", fg=TEXT_COLOR, bd=0, height=3, anchor=tk.W, padx=30, command=cmd)
            btn.pack(fill=tk.X)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=ACCENT_COLOR))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg="#34495E"))

        # Main Content Area
        self.content_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.content_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Default view
        self.show_billing()

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_billing(self):
        self.clear_content()
        BillingSystem(self.content_frame)

    def show_products(self):
        self.clear_content()
        ProductManager(self.content_frame)

    def show_customers(self):
        self.clear_content()
        CustomerManager(self.content_frame)

    def show_reports(self):
        self.clear_content()
        ReportsManager(self.content_frame)

    def show_inventory(self):
        self.clear_content()
        ReportsManager(self.content_frame) # Reusing report manager but focus inventory (which is default in its notebook)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            start_app()

def start_app():
    # Attempt to initialize DB first
    if not initialize_database():
        messagebox.showerror("Setup Error", "Failed to initialize database. Ensure the application has write permissions in this folder.")
        return
        
    root = tk.Tk()
    
    def on_login_success(user):
        for widget in root.winfo_children():
            widget.destroy()
        ShopManagementApp(root, user)
        
    LoginWindow(root, on_login_success)
    root.mainloop()

if __name__ == "__main__":
    start_app()
