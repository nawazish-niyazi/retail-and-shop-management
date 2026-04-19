import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from database import get_db_connection
from utils import PRIMARY_COLOR, TEXT_COLOR, BG_COLOR, SUBTITLE_FONT, NORMAL_FONT, SMALL_FONT, ACCENT_COLOR, SUCCESS_COLOR, DANGER_COLOR, BLACK_TEXT, center_window
import sqlite3
import datetime
import os

class BillingSystem:
    def __init__(self, parent_frame):
        self.frame = parent_frame
        self.frame.configure(bg=BG_COLOR)
        self.cart = []
        self.total = 0.0
        self.selected_customer_id = None
        
        # Main Layout: Left(Product Lookup & Cart) and Right(Bill Details & Payment)
        main_paned = tk.PanedWindow(self.frame, orient=tk.HORIZONTAL, bg=BG_COLOR)
        main_paned.pack(fill=tk.BOTH, expand=True)
        
        left_frame = tk.Frame(main_paned, bg=BG_COLOR, padx=10, pady=10)
        main_paned.add(left_frame, width=800)
        
        right_frame = tk.Frame(main_paned, bg=BG_COLOR, padx=10, pady=10)
        main_paned.add(right_frame)
        
        # --- LEFT FRAME: Product Search and Cart ---
        search_label = tk.Label(left_frame, text="🛒 POS Billing System", font=SUBTITLE_FONT, bg=BG_COLOR, fg=PRIMARY_COLOR)
        search_label.pack(pady=(0, 20))
        
        # Search Section
        lookup_frame = tk.Frame(left_frame, bg=BG_COLOR)
        lookup_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(lookup_frame, text="Barcode / Product Name:", bg=BG_COLOR).pack(side=tk.LEFT)
        self.search_entry = ttk.Entry(lookup_frame, font=NORMAL_FONT)
        self.search_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.search_entry.bind('<KeyRelease>', self.on_product_typing)
        self.search_entry.bind('<Return>', lambda e: self.search_product())
        
        # Suggestions Listbox (Floating)
        self.suggestion_list = tk.Listbox(self.frame, font=SMALL_FONT, bg="#FFFFFF", height=5)
        self.suggestion_list.bind('<<ListboxSelect>>', self.on_suggestion_select)
        self.suggestion_list.bind('<Return>', self.on_suggestion_select)
        
        ttk.Button(lookup_frame, text="Search & Add", command=self.search_product).pack(side=tk.LEFT)
        
        # Cart Table
        cart_frame = tk.Frame(left_frame, bg=BG_COLOR)
        cart_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ("ID", "Name", "Price", "Qty", "Total")
        self.cart_tree = ttk.Treeview(cart_frame, columns=columns, show="headings")
        for col in columns:
            self.cart_tree.heading(col, text=col)
            self.cart_tree.column(col, width=100)
            
        self.cart_tree.pack(fill=tk.BOTH, expand=True)
        
        # Cart Controls
        cart_btn_frame = tk.Frame(left_frame, bg=BG_COLOR)
        cart_btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(cart_btn_frame, text="Remove Selected", command=self.remove_item).pack(side=tk.LEFT, padx=5)
        ttk.Button(cart_btn_frame, text="Clear Cart", command=self.clear_cart).pack(side=tk.LEFT, padx=5)
        
        # --- RIGHT FRAME: Customer & Checkout ---
        # Customer Info
        cust_frame = tk.LabelFrame(right_frame, text="Customer Information", bg=BG_COLOR, font=NORMAL_FONT, padx=10, pady=10)
        cust_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(cust_frame, text="Search Phone:", bg=BG_COLOR).pack(anchor=tk.W)
        self.cust_search_entry = ttk.Entry(cust_frame, font=NORMAL_FONT)
        self.cust_search_entry.pack(fill=tk.X, pady=5)
        self.cust_search_entry.bind('<Return>', lambda e: self.search_customer())
        
        self.cust_info_label = tk.Label(cust_frame, text="No customer selected", font=SMALL_FONT, bg=BG_COLOR, fg="#7F8C8D")
        self.cust_info_label.pack(pady=5)
        
        # Summary
        summary_frame = tk.LabelFrame(right_frame, text="Bill Summary", bg=BG_COLOR, font=NORMAL_FONT, padx=10, pady=10)
        summary_frame.pack(fill=tk.BOTH, expand=True)
        
        # Total
        tk.Label(summary_frame, text="Subtotal:", font=NORMAL_FONT, bg=BG_COLOR).pack(anchor=tk.W, pady=5)
        self.subtotal_label = tk.Label(summary_frame, text="₹ 0.00", font=("Segoe UI", 24, "bold"), bg=BG_COLOR, fg=PRIMARY_COLOR)
        self.subtotal_label.pack(anchor=tk.W, pady=5)
        
        # Discount
        tk.Label(summary_frame, text="Discount (%):", bg=BG_COLOR).pack(anchor=tk.W, pady=5)
        self.discount_entry = ttk.Entry(summary_frame, font=NORMAL_FONT)
        self.discount_entry.insert(0, "0")
        self.discount_entry.pack(fill=tk.X, pady=5)
        self.discount_entry.bind('<KeyRelease>', lambda e: self.update_total_display())
        
        # Final Total
        tk.Label(summary_frame, text="Final Amount:", font=NORMAL_FONT, bg=BG_COLOR).pack(anchor=tk.W, pady=5)
        self.final_label = tk.Label(summary_frame, text="₹ 0.00", font=("Segoe UI", 24, "bold"), bg=BG_COLOR, fg=SUCCESS_COLOR)
        self.final_label.pack(anchor=tk.W, pady=5)
        
        # Actions
        checkout_btn = tk.Button(right_frame, text="GENERATE BILL", font=("Segoe UI", 16, "bold"), bg=SUCCESS_COLOR, fg=TEXT_COLOR, command=self.generate_bill)
        checkout_btn.pack(fill=tk.X, pady=10)
        
        self.search_entry.focus()

    def on_product_typing(self, event):
        # Ignore arrow keys
        if event.keysym in ("Up", "Down", "Escape"):
            if event.keysym == "Down":
                self.suggestion_list.focus_set()
                self.suggestion_list.selection_set(0)
            return

        query = self.search_entry.get().strip()
        if len(query) < 2:
            self.suggestion_list.place_forget()
            return
            
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM products WHERE name LIKE ? OR barcode LIKE ? LIMIT 10", (f"%{query}%", f"%{query}%"))
            results = [row['name'] for row in cursor.fetchall()]
            
            if results:
                self.suggestion_list.delete(0, tk.END)
                for item in results:
                    self.suggestion_list.insert(tk.END, item)
                
                # Position the listbox exactly below the entry
                x = self.search_entry.winfo_x() + 10 # Adding some padding for the lookup frame
                y = self.search_entry.winfo_y() + self.search_entry.winfo_height() + 120 # Offset from header/title
                self.suggestion_list.place(x=x, y=y, width=self.search_entry.winfo_width())
                self.suggestion_list.lift()
            else:
                self.suggestion_list.place_forget()
        finally:
            conn.close()

    def on_suggestion_select(self, event):
        if not self.suggestion_list.curselection(): return
        index = self.suggestion_list.curselection()[0]
        name = self.suggestion_list.get(index)
        
        self.search_entry.delete(0, tk.END)
        self.search_entry.insert(0, name)
        self.suggestion_list.place_forget()
        self.search_product()
        self.search_entry.focus()

    def search_product(self):
        self.suggestion_list.place_forget()
        code = self.search_entry.get().strip()
        if not code: return
        
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE barcode = ? OR name = ?", (code, code))
            product = cursor.fetchone()
            
            if product:
                if product['stock'] <= 0:
                    messagebox.showwarning("Out of Stock", f"{product['name']} is out of stock!")
                    return
                self.add_to_cart_logic(product)
                self.search_entry.delete(0, tk.END)
            else:
                messagebox.showerror("Not Found", "Product not found!")
        finally:
            conn.close()

    def add_to_cart_logic(self, product):
        # Check if already in cart
        for idx, item in enumerate(self.cart):
            if item['id'] == product['product_id']:
                if self.cart[idx]['qty'] + 1 > product['stock']:
                    messagebox.showwarning("Incomplete", "Not enough stock!")
                    return
                self.cart[idx]['qty'] += 1
                self.cart[idx]['total'] = self.cart[idx]['qty'] * self.cart[idx]['price']
                self.refresh_cart_tree()
                return
        
        # Add new
        self.cart.append({
            'id': product['product_id'],
            'name': product['name'],
            'price': float(product['price']),
            'qty': 1,
            'total': float(product['price'])
        })
        self.refresh_cart_tree()

    def refresh_cart_tree(self):
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
            
        self.total = 0
        for item in self.cart:
            self.cart_tree.insert("", tk.END, values=(item['id'], item['name'], item['price'], item['qty'], item['total']))
            self.total += item['total']
            
        self.update_total_display()

    def update_total_display(self):
        try:
            discount_pct = float(self.discount_entry.get().strip() if self.discount_entry.get().strip() else 0)
        except ValueError:
            discount_pct = 0
            
        discount_amt = (self.total * discount_pct) / 100
        final_total = self.total - discount_amt
        
        self.subtotal_label.config(text=f"₹ {self.total:.2f}")
        self.final_label.config(text=f"₹ {max(0, final_total):.2f}")

    def remove_item(self):
        selected = self.cart_tree.selection()
        if not selected: return
        
        item_id = self.cart_tree.item(selected[0])['values'][0]
        self.cart = [item for item in self.cart if item['id'] != item_id]
        self.refresh_cart_tree()

    def clear_cart(self):
        self.cart = []
        self.refresh_cart_tree()

    def search_customer(self):
        phone = self.cust_search_entry.get().strip()
        if not phone: return
        
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM customers WHERE phone = ?", (phone,))
            cust = cursor.fetchone()
            
            if cust:
                self.selected_customer_id = cust['customer_id']
                self.cust_info_label.config(text=f"✅ {cust['name']} ({cust['phone']})", fg=SUCCESS_COLOR)
            else:
                self.selected_customer_id = None
                self.cust_info_label.config(text="❌ Customer not found", fg=DANGER_COLOR)
        finally:
            conn.close()

    def generate_bill(self):
        if not self.cart:
            messagebox.showwarning("Empty Cart", "Cart is empty!")
            return

        # Step 1: Customer Prompt
        if not self.selected_customer_id:
            self.show_customer_prompt()
        else:
            # Step 2: Show Preview
            self.show_bill_preview()

    def show_customer_prompt(self):
        self.prompt_win = tk.Toplevel(self.frame)
        self.prompt_win.title("Customer Details")
        self.prompt_win.geometry("300x250")
        center_window(self.prompt_win, 300, 250)
        self.prompt_win.configure(bg=BG_COLOR)
        
        tk.Label(self.prompt_win, text="👤 Enter Customer Details", font=NORMAL_FONT, bg=BG_COLOR).pack(pady=10)
        
        tk.Label(self.prompt_win, text="Name:", bg=BG_COLOR).pack(anchor=tk.W, padx=20)
        ent_name = ttk.Entry(self.prompt_win)
        ent_name.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(self.prompt_win, text="Phone:", bg=BG_COLOR).pack(anchor=tk.W, padx=20)
        ent_phone = ttk.Entry(self.prompt_win)
        ent_phone.pack(fill=tk.X, padx=20, pady=5)
        
        def save_and_proceed():
            name = ent_name.get().strip()
            phone = ent_phone.get().strip()
            if not phone:
                messagebox.showwarning("Required", "Phone number is required for records!")
                return
            
            conn = get_db_connection()
            try:
                cursor = conn.cursor()
                # Use sqlite3.Row for field access if needed, here we use indices for simplicity or Row access
                cursor.execute("SELECT customer_id FROM customers WHERE phone = ?", (phone,))
                res = cursor.fetchone()
                if res:
                    self.selected_customer_id = res['customer_id']
                else:
                    cursor.execute("INSERT INTO customers (name, phone) VALUES (?, ?)", (name, phone))
                    self.selected_customer_id = cursor.lastrowid
                conn.commit()
                self.prompt_win.destroy()
                self.show_bill_preview()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save customer: {e}")
            finally:
                conn.close()

        ttk.Button(self.prompt_win, text="Next: Review Bill", command=save_and_proceed).pack(pady=20)

    def show_bill_preview(self):
        self.preview_win = tk.Toplevel(self.frame)
        self.preview_win.title("📄 Bill Preview")
        self.preview_win.geometry("500x750")
        center_window(self.preview_win, 500, 750)
        self.preview_win.configure(bg="#FFFFFF")
        
        tk.Label(self.preview_win, text="INVOICE PREVIEW", font=("Segoe UI", 16, "bold"), bg="#FFFFFF", fg=PRIMARY_COLOR, pady=10).pack()
        
        # Details Area (List of items)
        details_frame = tk.Frame(self.preview_win, bg="#F9F9F9", padx=10, pady=10)
        details_frame.pack(fill=tk.BOTH, expand=False, padx=20, pady=10)
        
        # Items Table Preview
        preview_tree = ttk.Treeview(details_frame, columns=("Product", "Price", "Qty", "Total"), show="headings", height=8)
        for col in ("Product", "Price", "Qty", "Total"):
            preview_tree.heading(col, text=col)
            preview_tree.column(col, width=100)
        preview_tree.pack(fill=tk.BOTH, expand=True)
        
        for item in self.cart:
            preview_tree.insert("", tk.END, values=(item['name'], item['price'], item['qty'], item['total']))
            
        # Summary
        try:
            discount_pct = float(self.discount_entry.get().strip() if self.discount_entry.get().strip() else 0)
        except ValueError: discount_pct = 0
            
        final_amt = self.total - (self.total * discount_pct / 100)
        
        summary_frame = tk.Frame(self.preview_win, bg="#FFFFFF", pady=10)
        summary_frame.pack(fill=tk.X, padx=20)
        
        tk.Label(summary_frame, text=f"Subtotal: ₹ {self.total:.2f}", font=NORMAL_FONT, bg="#FFFFFF").pack(anchor=tk.E)
        tk.Label(summary_frame, text=f"Discount: {discount_pct}%", font=NORMAL_FONT, bg="#FFFFFF", fg=DANGER_COLOR).pack(anchor=tk.E)
        tk.Label(summary_frame, text=f"Total Payable: ₹ {final_amt:.2f}", font=("Segoe UI", 14, "bold"), bg="#FFFFFF", fg=SUCCESS_COLOR).pack(anchor=tk.E)
        
        btn_frame = tk.Frame(self.preview_win, bg="#FFFFFF", pady=30, padx=20)
        btn_frame.pack(fill=tk.X)
        
        def download_preview():
            # Ensure invoices directory exists
            if not os.path.exists("invoices"):
                os.makedirs("invoices")
            
            filename = f"invoices/Preview_{datetime.datetime.now().strftime('%H%M%S')}.pdf"
            self.print_bill_pdf("PREVIEW", final_amt, self.cart.copy(), save_as=filename)
            messagebox.showinfo("Success", f"Preview saved to: {filename}")

        ttk.Button(btn_frame, text="❌ Cancel", command=self.preview_win.destroy).pack(side=tk.LEFT, padx=5, expand=True)
        ttk.Button(btn_frame, text="📥 Quick Download", command=download_preview).pack(side=tk.LEFT, padx=5, expand=True)
        ttk.Button(btn_frame, text="✅ Confirm & Generate", command=lambda: [self.preview_win.destroy(), self.process_bill_transaction()]).pack(side=tk.LEFT, padx=5, expand=True)

    def process_bill_transaction(self):
        try:
            discount_pct = float(self.discount_entry.get().strip() if self.discount_entry.get().strip() else 0)
        except ValueError:
            messagebox.showerror("Error", "Invalid discount value!")
            return

        final_amount = self.total - (self.total * discount_pct / 100)
        
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO bills (customer_id, total_amount, discount, final_amount) VALUES (?, ?, ?, ?)", 
                           (self.selected_customer_id, self.total, discount_pct, final_amount))
            bill_id = cursor.lastrowid
            
            for item in self.cart:
                cursor.execute("INSERT INTO bill_items (bill_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
                               (bill_id, item['id'], item['qty'], item['price']))
                cursor.execute("UPDATE products SET stock = stock - ? WHERE product_id = ?", (item['qty'], item['id']))
            
            conn.commit()
            
            # Show Custom Success Window with Options
            self.show_post_bill_options(bill_id, final_amount)
            
            self.clear_cart()
            self.cust_search_entry.delete(0, tk.END)
            self.cust_info_label.config(text="No customer selected", fg="#7F8C8D")
            self.selected_customer_id = None
        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Transaction failed: {e}")
        finally:
            conn.close()

    def show_post_bill_options(self, bill_id, final_amount):
        res_win = tk.Toplevel(self.frame)
        res_win.title("✅ Bill Generated")
        res_win.geometry("400x300")
        center_window(res_win, 400, 300)
        res_win.configure(bg="#FFFFFF")
        
        tk.Label(res_win, text=f"SUCCESS!", font=("Segoe UI", 18, "bold"), fg=SUCCESS_COLOR, bg="#FFFFFF", pady=20).pack()
        tk.Label(res_win, text=f"Bill ID: {bill_id} | Amount: ₹ {final_amount:.2f}", font=NORMAL_FONT, bg="#FFFFFF").pack()
        
        btn_frame = tk.Frame(res_win, bg="#FFFFFF", pady=30)
        btn_frame.pack()
        
        items_copy = self.cart.copy() # Capture current cart state for printing

        def handle_print():
            self.print_bill_pdf(bill_id, final_amount, items_copy)
            res_win.destroy()

        def handle_download():
            file_path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")], initialfile=f"Bill_{bill_id}.pdf")
            if file_path:
                self.print_bill_pdf(bill_id, final_amount, items_copy, save_as=file_path)
            res_win.destroy()

        ttk.Button(btn_frame, text="🖨️ Direct Print", command=handle_print).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="📥 Download / Save As", command=handle_download).pack(side=tk.LEFT, padx=10)
        
        tk.Button(res_win, text="Done (New Bill)", bg=ACCENT_COLOR, fg="white", bd=0, padx=20, pady=5, command=res_win.destroy).pack(pady=10)

    def print_bill_pdf(self, bill_id, final_amount, bill_items, save_as=None):
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.pdfgen import canvas
            import os
            
            # Ensure invoices directory exists if not absolute path
            if save_as and not os.path.isabs(save_as):
                if not os.path.exists("invoices"): os.makedirs("invoices")
            
            # Normalize and Get Absolute Path for Windows
            filename = save_as if save_as else f"invoices/bill_{bill_id}.pdf"
            abs_filename = os.path.abspath(filename)

            c = canvas.Canvas(abs_filename, pagesize=letter)
            c.setFont("Helvetica-Bold", 20)
            c.drawString(200, 750, "RETAIL SHOP RECEIPT")
            c.setFont("Helvetica", 12)
            c.drawString(50, 710, f"Bill ID: {bill_id}")
            c.drawString(400, 710, f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}")
            
            c.line(50, 700, 550, 700)
            c.drawString(50, 680, "Product Name")
            c.drawString(300, 680, "Price")
            c.drawString(400, 680, "Qty")
            c.drawString(500, 680, "Total")
            c.line(50, 675, 550, 675)
            
            y = 650
            for item in bill_items:
                c.drawString(50, y, item['name'])
                c.drawString(300, y, str(item['price']))
                c.drawString(400, y, str(item['qty']))
                c.drawString(500, y, str(item['total']))
                y -= 20
                
            c.line(50, y, 550, y)
            c.setFont("Helvetica-Bold", 14)
            c.drawString(400, y-30, f"Grand Total: ₹ {final_amount:.2f}")
            c.setFont("Helvetica", 10)
            c.drawString(200, y-80, "Thank you for shopping with us!")
            
            c.save()
            
            # Start file using Absolute Path to fix WinError 2
            if os.path.exists(abs_filename):
                os.startfile(abs_filename)
            else:
                raise FileNotFoundError(f"PDF creation failed at {abs_filename}")
        except Exception as e:
            messagebox.showerror("Print Error", f"Could not generate PDF: {e}")

