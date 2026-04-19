import tkinter as tk
from tkinter import ttk, messagebox
import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageTk
import os

# Modern Theme Colors
PRIMARY_COLOR = "#2C3E50"  # Dark Blueish Gray
SECONDARY_COLOR = "#34495E"
ACCENT_COLOR = "#3498DB"   # Bright Blue
SUCCESS_COLOR = "#27AE60"  # Green
DANGER_COLOR = "#C0392B"   # Red
BG_COLOR = "#ECF0F1"       # Light Gray
TEXT_COLOR = "#FFFFFF"     # White
BLACK_TEXT = "#2D3436"

# Common Fonts
TITLE_FONT = ("Segoe UI", 24, "bold")
SUBTITLE_FONT = ("Segoe UI", 18, "bold")
NORMAL_FONT = ("Segoe UI", 12)
SMALL_FONT = ("Segoe UI", 10)

def center_window(window, width, height):
    """Centers the window on the screen."""
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    window.geometry(f'{width}x{height}+{x}+{y}')

def apply_custom_style():
    """Applies modern styling to ttk widgets."""
    style = ttk.Style()
    style.theme_use('clam')
    
    # Configure Treeview colors
    style.configure("Treeview",
                    background="#FFFFFF",
                    foreground=BLACK_TEXT,
                    rowheight=35,
                    fieldbackground="#FFFFFF",
                    font=SMALL_FONT)
    style.map("Treeview", background=[('selected', ACCENT_COLOR)])
    
    # Configure Treeview Header
    style.configure("Treeview.Heading",
                    background=PRIMARY_COLOR,
                    foreground=TEXT_COLOR,
                    font=("Segoe UI", 11, "bold"))
    
    # Configure TButton
    style.configure("TButton",
                    font=NORMAL_FONT,
                    padding=10,
                    background=ACCENT_COLOR,
                    foreground=TEXT_COLOR)
    style.map("TButton", background=[('active', SECONDARY_COLOR)])

def generate_barcode(code, filename="barcode"):
    """Generates a barcode image for a product code."""
    try:
        EAN = barcode.get_barcode_class('code128')
        ean = EAN(code, writer=ImageWriter())
        # Ensure temp directory exists if it's meant to be temp
        path = ean.save(filename)
        return path
    except Exception as e:
        print(f"Error generating barcode: {e}")
        return None

def clear_frames(root):
    """Destroys all existing children widgets in root."""
    for widget in root.winfo_children():
        widget.destroy()
