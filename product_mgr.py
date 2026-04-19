import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from database import get_db_connection
from utils import PRIMARY_COLOR, TEXT_COLOR, BG_COLOR, TITLE_FONT, SUBTITLE_FONT, NORMAL_FONT, SMALL_FONT, ACCENT_COLOR, SUCCESS_COLOR, DANGER_COLOR, BLACK_TEXT, generate_barcode

class ProductManager:
    def __init__(self, parent_frame):
        self.frame = parent_frame
        self.frame.configure(bg=BG_COLOR)
        
        # Title
        tk.Label(self.frame, text="📦 Product Management", font=SUBTITLE_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=20)
        
        # Upper Control Panel
        control_frame = tk.Frame(self.frame, bg=BG_COLOR, padx=20)
        control_frame.pack(fill=tk.X)
        
        # Form Frame
        form_frame = tk.LabelFrame(control_frame, text="Add / Update Product", font=NORMAL_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR, padx=20, pady=10)
        form_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Fields
        tk.Label(form_frame, text="Name:", bg=BG_COLOR).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(form_frame, width=30)
        self.name_entry.grid(row=0, column=1, pady=5, padx=5)
        
        tk.Label(form_frame, text="Category:", bg=BG_COLOR).grid(row=0, column=2, sticky=tk.W, pady=5)
        self.category_entry = ttk.Entry(form_frame, width=30)
        self.category_entry.grid(row=0, column=3, pady=5, padx=5)
        
        tk.Label(form_frame, text="Price:", bg=BG_COLOR).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.price_entry = ttk.Entry(form_frame, width=30)
        self.price_entry.grid(row=1, column=1, pady=5, padx=5)
        
        tk.Label(form_frame, text="Stock:", bg=BG_COLOR).grid(row=1, column=2, sticky=tk.W, pady=5)
        self.stock_entry = ttk.Entry(form_frame, width=30)
        self.stock_entry.grid(row=1, column=3, pady=5, padx=5)
        
        tk.Label(form_frame, text="Barcode:", bg=BG_COLOR).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.barcode_entry = ttk.Entry(form_frame, width=30)
        self.barcode_entry.grid(row=2, column=1, pady=5, padx=5)
        
        # Buttons Frame
        btn_frame = tk.Frame(form_frame, bg=BG_COLOR)
        btn_frame.grid(row=3, column=0, columnspan=4, pady=20)
        
        ttk.Button(btn_frame, text="Add Product", command=self.add_product).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Update selected", command=self.update_product).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Delete selected", command=self.delete_product).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Clear Fields", command=self.clear_fields).pack(side=tk.LEFT, padx=10)
        
        # List View and Search
        list_frame = tk.Frame(self.frame, bg=BG_COLOR, padx=20, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Search Bar
        search_frame = tk.Frame(list_frame, bg=BG_COLOR)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, text="Search by Name/Barcode:", bg=BG_COLOR).pack(side=tk.LEFT)
        self.search_entry = ttk.Entry(search_frame)
        self.search_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.search_entry.bind('<KeyRelease>', lambda e: self.fetch_products())
        
        # Table
        columns = ("ID", "Name", "Category", "Price", "Stock", "Barcode")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
            
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind('<<TreeviewSelect>>', self.fill_fields_from_selection)
        
        self.fetch_products()

    def fetch_products(self):
        query = self.search_entry.get().strip()
        conn = get_db_connection()
        if not conn: return
        try:
            cursor = conn.cursor()
            if query:
                cursor.execute("SELECT * FROM products WHERE name LIKE ? OR barcode LIKE ?", (f"%{query}%", f"%{query}%"))
            else:
                cursor.execute("SELECT * FROM products")
            
            # Clear tree
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            for row in cursor.fetchall():
                self.tree.insert("", tk.END, values=(row['product_id'], row['name'], row['category'], row['price'], row['stock'], row['barcode']))
        except Exception as e:
            messagebox.showerror("Error", f"Error fetching products: {e}")
        finally:
            conn.close()

    def add_product(self):
        name = self.name_entry.get().strip()
        category = self.category_entry.get().strip()
        price = self.price_entry.get().strip()
        stock = self.stock_entry.get().strip()
        barcode_val = self.barcode_entry.get().strip()
        
        if not name or not price or not barcode_val:
            messagebox.showwarning("Incomplete Data", "Name, Price, and Barcode are required!")
            return
            
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO products (name, category, price, stock, barcode) VALUES (?, ?, ?, ?, ?)", 
                           (name, category, price, stock if stock else 0, barcode_val))
            conn.commit()
            messagebox.showinfo("Success", "Product added successfully!")
            self.clear_fields()
            self.fetch_products()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Duplicate Barcode!")
        except Exception as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def update_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select item", "Please select a product to update.")
            return
            
        product_id = self.tree.item(selected[0])['values'][0]
        
        name = self.name_entry.get().strip()
        category = self.category_entry.get().strip()
        price = self.price_entry.get().strip()
        stock = self.stock_entry.get().strip()
        barcode_val = self.barcode_entry.get().strip()

        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE products SET name=?, category=?, price=?, stock=?, barcode=? WHERE product_id=?", 
                           (name, category, price, stock, barcode_val, product_id))
            conn.commit()
            messagebox.showinfo("Success", "Product updated successfully!")
            self.fetch_products()
        except Exception as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def delete_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select item", "Please select a product to delete.")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this product?"):
            product_id = self.tree.item(selected[0])['values'][0]
            conn = get_db_connection()
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM products WHERE product_id=?", (product_id,))
                conn.commit()
                messagebox.showinfo("Success", "Product deleted successfully!")
                self.fetch_products()
                self.clear_fields()
            except Exception as err:
                messagebox.showerror("Error", f"Error: {err}")
            finally:
                conn.close()

    def clear_fields(self):
        self.name_entry.delete(0, tk.END)
        self.category_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)
        self.stock_entry.delete(0, tk.END)
        self.barcode_entry.delete(0, tk.END)

    def fill_fields_from_selection(self, event):
        selected = self.tree.selection()
        if not selected: return
        
        values = self.tree.item(selected[0])['values']
        self.clear_fields()
        self.name_entry.insert(0, values[1])
        self.category_entry.insert(0, values[2])
        self.price_entry.insert(0, values[3])
        self.stock_entry.insert(0, values[4])
        self.barcode_entry.insert(0, values[5])

