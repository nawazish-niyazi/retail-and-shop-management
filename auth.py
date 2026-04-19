import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from database import get_db_connection
from utils import PRIMARY_COLOR, TEXT_COLOR, BG_COLOR, TITLE_FONT, NORMAL_FONT, SMALL_FONT, ACCENT_COLOR, center_window, apply_custom_style

class LoginWindow:
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.root.title("🛒 Admin Login - Shop Management System")
        self.root.geometry("400x500")
        self.root.configure(bg=BG_COLOR)
        
        center_window(self.root, 400, 500)
        apply_custom_style()
        
        self.create_widgets()

    def create_widgets(self):
        # Header Frame
        header = tk.Frame(self.root, bg=PRIMARY_COLOR, height=120)
        header.pack(fill=tk.X)
        
        tk.Label(header, text="RETAIL POS", font=TITLE_FONT, fg=TEXT_COLOR, bg=PRIMARY_COLOR).pack(pady=40)
        
        # Login Form Frame
        form_frame = tk.Frame(self.root, bg=BG_COLOR, padx=40, pady=40)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame, text="Username", font=NORMAL_FONT, bg=BG_COLOR).pack(anchor=tk.W, pady=(0, 5))
        self.username_entry = ttk.Entry(form_frame, font=NORMAL_FONT)
        self.username_entry.pack(fill=tk.X, pady=(0, 20))
        self.username_entry.focus()
        
        tk.Label(form_frame, text="Password", font=NORMAL_FONT, bg=BG_COLOR).pack(anchor=tk.W, pady=(0, 5))
        self.password_entry = ttk.Entry(form_frame, font=NORMAL_FONT, show="*")
        self.password_entry.pack(fill=tk.X, pady=(0, 30))
        
        login_btn = ttk.Button(form_frame, text="Login Securely", style="TButton", command=self.handle_login)
        login_btn.pack(fill=tk.X)
        
        # Binding Enter key to login
        self.root.bind("<Return>", lambda event: self.handle_login())

        footer = tk.Label(self.root, text="Default: admin / admin123", font=SMALL_FONT, bg=BG_COLOR, fg="#7F8C8D")
        footer.pack(side=tk.BOTTOM, pady=10)

    def handle_login(self):
        try:
            username = self.username_entry.get().strip()
            password = self.password_entry.get().strip()
        except tk.TclError:
            return  # Widget already destroyed
        
        if not username or not password:
            messagebox.showwarning("Login Failed", "Username and Password are required!")
            return
            
        conn = get_db_connection()
        if not conn:
            messagebox.showerror("Error", "Could not connect to database.")
            return

        try:
            # dictionary=True not needed as row_factory=sqlite3.Row is set in get_db_connection
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
            user = cursor.fetchone()
            
            if user:
                self.on_login_success(user)
            else:
                messagebox.showerror("Login Error", "Invalid Username or Password!")
        except Exception as e:
            messagebox.showerror("Error", f"Error querying database: {e}")
        finally:
            conn.close()

if __name__ == "__main__":
    from database import initialize_database
    initialize_database() # Ensure tables are ready
    root = tk.Tk()
    def success(user): 
        print(f"Logged in as {user['username']}")
        root.destroy()
    LoginWindow(root, success)
    root.mainloop()

