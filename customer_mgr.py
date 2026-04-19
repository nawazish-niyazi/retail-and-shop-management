import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from database import get_db_connection
from utils import PRIMARY_COLOR, TEXT_COLOR, BG_COLOR, SUBTITLE_FONT, NORMAL_FONT, ACCENT_COLOR

class CustomerManager:
    def __init__(self, parent_frame):
        self.frame = parent_frame
        self.frame.configure(bg=BG_COLOR)
        
        # Title
        tk.Label(self.frame, text="👤 Customer Management", font=SUBTITLE_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=20)
        
        # Form
        form_frame = tk.LabelFrame(self.frame, text="Customer Details", font=NORMAL_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR, padx=20, pady=10)
        form_frame.pack(fill=tk.X, padx=20)
        
        tk.Label(form_frame, text="Name:", bg=BG_COLOR).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.name_entry = ttk.Entry(form_frame, width=40)
        self.name_entry.grid(row=0, column=1, pady=5, padx=5)
        
        tk.Label(form_frame, text="Phone:", bg=BG_COLOR).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.phone_entry = ttk.Entry(form_frame, width=40)
        self.phone_entry.grid(row=1, column=1, pady=5, padx=5)
        
        tk.Label(form_frame, text="Email:", bg=BG_COLOR).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.email_entry = ttk.Entry(form_frame, width=40)
        self.email_entry.grid(row=2, column=1, pady=5, padx=5)
        
        btn_frame = tk.Frame(form_frame, bg=BG_COLOR)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=15)
        
        ttk.Button(btn_frame, text="Add Customer", command=self.add_customer).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Update selected", command=self.update_customer).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Delete selected", command=self.delete_customer).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Clear", command=self.clear_fields).pack(side=tk.LEFT, padx=10)
        
        # List View
        list_frame = tk.Frame(self.frame, bg=BG_COLOR, padx=20, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        search_frame = tk.Frame(list_frame, bg=BG_COLOR)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(search_frame, text="Search by Name/Phone:", bg=BG_COLOR).pack(side=tk.LEFT)
        self.search_entry = ttk.Entry(search_frame)
        self.search_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.search_entry.bind('<KeyRelease>', lambda e: self.fetch_customers())
        
        columns = ("ID", "Name", "Phone", "Email")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150)
            
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind('<<TreeviewSelect>>', self.fill_fields_from_selection)
        
        self.fetch_customers()

    def fetch_customers(self):
        query = self.search_entry.get().strip()
        conn = get_db_connection()
        if not conn: return
        try:
            cursor = conn.cursor()
            if query:
                cursor.execute("SELECT * FROM customers WHERE name LIKE ? OR phone LIKE ?", (f"%{query}%", f"%{query}%"))
            else:
                cursor.execute("SELECT * FROM customers")
            
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            for row in cursor.fetchall():
                self.tree.insert("", tk.END, values=(row['customer_id'], row['name'], row['phone'], row['email']))
        except Exception as e:
            messagebox.showerror("Error", f"Error fetching customers: {e}")
        finally:
            conn.close()

    def add_customer(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        
        if not name or not phone:
            messagebox.showwarning("Incomplete Data", "Name and Phone are required!")
            return
            
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)", (name, phone, email))
            conn.commit()
            messagebox.showinfo("Success", "Customer added successfully!")
            self.clear_fields()
            self.fetch_customers()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Duplicate Phone number!")
        except Exception as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def update_customer(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select item", "Please select a customer to update.")
            return
            
        customer_id = self.tree.item(selected[0])['values'][0]
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()

        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE customers SET name=?, phone=?, email=? WHERE customer_id=?", (name, phone, email, customer_id))
            conn.commit()
            messagebox.showinfo("Success", "Customer updated successfully!")
            self.fetch_customers()
        except Exception as err:
            messagebox.showerror("Error", f"Error: {err}")
        finally:
            conn.close()

    def delete_customer(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Select item", "Please select a customer to delete.")
            return
            
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this customer?"):
            customer_id = self.tree.item(selected[0])['values'][0]
            conn = get_db_connection()
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM customers WHERE customer_id=?", (customer_id,))
                conn.commit()
                messagebox.showinfo("Success", "Customer deleted successfully!")
                self.fetch_customers()
                self.clear_fields()
            except Exception as err:
                messagebox.showerror("Error", f"Error: {err}")
            finally:
                conn.close()

    def clear_fields(self):
        self.name_entry.delete(0, tk.END)
        self.phone_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)

    def fill_fields_from_selection(self, event):
        selected = self.tree.selection()
        if not selected: return
        
        values = self.tree.item(selected[0])['values']
        self.clear_fields()
        self.name_entry.insert(0, values[1])
        self.phone_entry.insert(0, values[2])
        self.email_entry.insert(0, values[3])

