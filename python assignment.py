import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
# SETTING 
DB_NAME = "inventory_new.db"
LOW_STOCK_LIMIT = 10
CATEGORIES = [
    "Electronics", "Stationery", "Furniture", "Food & Beverage",
    "Clothing", "Tools", "Cleaning Supplies", "Other"
]
UNITS = ["Piece", "Box", "Pack", "Kg", "Litre", "Set"]
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
# Color palette for a brighter, modern dashboard
COLORS = {
    "navy": "#172554", "blue": "#2563EB", "cyan": "#0891B2",
    "purple": "#7C3AED", "green": "#059669", "orange": "#D97706",
    "red": "#DC2626", "pink": "#DB2777", "surface": "#1E293B",
    "muted": "#94A3B8", "white": "#F8FAFC"
}
# -------------------- DATABASE -------------------
def connect_db():
    return sqlite3.connect(DB_NAME)
def create_table():
    """Create the table and safely add new columns to an older database."""
    with connect_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                unit TEXT NOT NULL DEFAULT 'Piece',
                supplier TEXT NOT NULL DEFAULT ''
            )
        """)
        # If you already have an older products table, add the new columns.
        existing_columns = {
            row[1] for row in conn.execute("PRAGMA table_info(products)")
        }
        if "unit" not in existing_columns:
            conn.execute(
                "ALTER TABLE products ADD COLUMN unit TEXT NOT NULL DEFAULT 'Piece'"
            )
        if "supplier" not in existing_columns:
            conn.execute(
                "ALTER TABLE products ADD COLUMN supplier TEXT NOT NULL DEFAULT ''"
            )
def code_exists(product_id):
    with connect_db() as conn:
        result = conn.execute(
            "SELECT product_id FROM products WHERE LOWER(product_id)=LOWER(?)",
            (product_id,)
        ).fetchone()

        if result:
            return True
        return False
def name_exists(name, supplier, exclude_id=None):
    with connect_db() as conn:
        query = """
            SELECT 1 FROM products
            WHERE LOWER(name)=LOWER(?) AND LOWER(supplier)=LOWER(?)
        """
        params = [name, supplier]
        if exclude_id is not None:
            query += " AND product_id != ?"
            params.append(exclude_id)
        return conn.execute(query, params).fetchone() is not None
def add_product(product):
    with connect_db() as conn:
        conn.execute("""
            INSERT INTO products
            (product_id, name, category, price, quantity, unit, supplier)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, product)
def update_product(product_id, name, category, price, quantity, unit, supplier):
    with connect_db() as conn:
        cursor = conn.execute("""
            UPDATE products
            SET name=?, category=?, price=?, quantity=?, unit=?, supplier=?
            WHERE product_id=?
        """, (name, category, price, quantity, unit, supplier, product_id))
        return cursor.rowcount
def delete_products(product_ids):
    with connect_db() as conn:
        cursor = conn.executemany(
            "DELETE FROM products WHERE product_id=?",
            [(product_id,) for product_id in product_ids]
        )
        return cursor.rowcount
def get_products(search_text=""):
    pattern = f"%{search_text}%"
    with connect_db() as conn:
        return conn.execute("""
            SELECT product_id, name, category, price, quantity, unit, supplier
            FROM products
            WHERE product_id LIKE ? OR name LIKE ? OR category LIKE ?
               OR supplier LIKE ? OR unit LIKE ?
            ORDER BY name
        """, (pattern, pattern, pattern, pattern, pattern)).fetchall()
def get_all_products():
    with connect_db() as conn:
        return conn.execute("""
            SELECT product_id, name, category, price, quantity, unit, supplier
            FROM products
            ORDER BY name
        """).fetchall()
# -------------------- APPLICATION -----------------
class InventoryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Inventory Management System")
        self.geometry("1320x780")
        self.minsize(1050, 680)
        create_table()
        self.selected_product_id = None
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.create_sidebar()
        self.create_main_area()
        self.refresh_table()
        self.refresh_dashboard()
    def create_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=205, corner_radius=0, fg_color="#111827")
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        ctk.CTkLabel(
            sidebar, text="INVENTORY\nMANAGEMENT",
            font=("Arial", 21, "bold"), justify="left", text_color="#67E8F9"
        ).pack(padx=18, pady=(35, 30), anchor="w")
        ctk.CTkLabel(
            sidebar, text="Python + CustomTkinter\nSQLite Database",
            font=("Arial", 11), text_color="#94A3B8"
        ).pack(side="bottom", pady=22)
    def create_main_area(self):
        self.main = ctk.CTkFrame(self, corner_radius=12)
        self.main.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(3, weight=1)
        header = ctk.CTkFrame(self.main, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(15, 5))
        header.grid_columnconfigure(0, weight=1)
        self.page_title = ctk.CTkLabel(
            header, text="Inventory Dashboard",
            font=("Arial", 26, "bold"), text_color="#67E8F9"
        )
        self.page_title.grid(row=0, column=0, sticky="w")
        self.stats_frame = ctk.CTkFrame(self.main, fg_color="transparent")
        self.stats_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=5)
        for col in range(4):
            self.stats_frame.grid_columnconfigure(col, weight=1)
        self.create_form()
        self.create_table()
    def create_form(self):
        form = ctk.CTkFrame(self.main, corner_radius=14, fg_color="#1E293B", border_width=1, border_color="#334155")
        form.grid(row=2, column=0, sticky="ew", padx=16, pady=8)
        for col in range(4):
            form.grid_columnconfigure(col, weight=1)
        ctk.CTkLabel(
            form, text="Product Information",
            font=("Arial", 18, "bold"), text_color="#A5B4FC"
        ).grid(row=0, column=0, columnspan=4, padx=12, pady=(10, 5), sticky="w")
        labels = ["Product ID", "Product Name", "Category", "Price (Birr)",
                  "Quantity", "Unit", "Supplier"]
        for index, label in enumerate(labels):
            row = 1 if index < 4 else 3
            col = index if index < 4 else index - 4
            ctk.CTkLabel(form, text=label).grid(
                row=row, column=col, padx=9, pady=(5, 2), sticky="w"
            )
        self.id_entry = ctk.CTkEntry(form, placeholder_text="e.g. P001")
        self.name_entry = ctk.CTkEntry(form, placeholder_text="Product name")
        self.category_box = ctk.CTkComboBox(form, values=CATEGORIES)
        self.price_entry = ctk.CTkEntry(form, placeholder_text="e.g. 120.50")
        self.quantity_entry = ctk.CTkEntry(form, placeholder_text="Whole number")
        self.unit_box = ctk.CTkComboBox(form, values=UNITS)
        self.supplier_entry = ctk.CTkEntry(form, placeholder_text="Supplier name")
        self.id_entry.grid(row=2, column=0, padx=9, pady=4, sticky="ew")
        self.name_entry.grid(row=2, column=1, padx=9, pady=4, sticky="ew")
        self.category_box.grid(row=2, column=2, padx=9, pady=4, sticky="ew")
        self.price_entry.grid(row=2, column=3, padx=9, pady=4, sticky="ew")
        self.quantity_entry.grid(row=4, column=0, padx=9, pady=4, sticky="ew")
        self.unit_box.grid(row=4, column=1, padx=9, pady=4, sticky="ew")
        self.supplier_entry.grid(row=4, column=2, padx=9, pady=4, sticky="ew")
        self.category_box.set(CATEGORIES[0])
        self.unit_box.set(UNITS[0])
        button_frame = ctk.CTkFrame(form, fg_color="transparent")
        button_frame.grid(row=4, column=3, padx=8, pady=4, sticky="e")
        ctk.CTkButton(
            button_frame, text="Add", width=75, command=self.add, fg_color="#059669", hover_color="#047857"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            button_frame, text="Update", width=85, command=self.update, fg_color="#2563EB", hover_color="#1D4ED8"
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            button_frame, text="Delete", width=80,
            fg_color="#DC2626", hover_color="#B91C1C",
            command=self.delete
        ).pack(side="left", padx=3)
        ctk.CTkButton(
            button_frame, text="Clear", width=70,
            fg_color="#64748B", hover_color="#475569",
            command=self.clear_form
        ).pack(side="left", padx=3)
    def create_table(self):
        table_frame = ctk.CTkFrame(self.main, corner_radius=14, fg_color="#1E293B", border_width=1, border_color="#334155")
        table_frame.grid(row=3, column=0, sticky="nsew", padx=16, pady=(5, 15))
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(1, weight=1)
        top = ctk.CTkFrame(table_frame, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=9, pady=8)
        top.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(
            top, text="Product Records", font=("Arial", 18, "bold"), text_color="#A5B4FC"
        ).grid(row=0, column=0, sticky="w")
        self.search_entry = ctk.CTkEntry(
            top, placeholder_text="Search ID, name, category, supplier or unit",
            width=290
        )
        self.search_entry.grid(row=0, column=1, padx=5)
        self.search_entry.bind("<Return>", lambda event: self.search())
        ctk.CTkButton(
            top, text="Search", width=80, command=self.search, fg_color="#7C3AED", hover_color="#6D28D9"
        ).grid(row=0, column=2, padx=3)
        ctk.CTkButton(
            top, text="Show All", width=80,
            fg_color="#0891B2", hover_color="#0E7490", command=self.refresh_table
        ).grid(row=0, column=3, padx=3)
        columns = ("id", "name", "category", "quantity", "unit",
                   "price", "supplier", "value")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings",
            height=10, selectmode="extended"
        )
        headings = {
            "id": "Product ID", "name": "Product Name",
            "category": "Category", "quantity": "Quantity",
            "unit": "Unit", "price": "Unit Price (Birr)",
            "supplier": "Supplier", "value": "Stock Value (Birr)"
        }
        widths = {
            "id": 85, "name": 145, "category": 110, "quantity": 80,
            "unit": 75, "price": 105, "supplier": 120, "value": 125
        }
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="center")
        self.tree.grid(row=1, column=0, sticky="nsew", padx=(8, 0), pady=5)
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.tree.yview
        )
        scrollbar.grid(row=1, column=1, sticky="ns", padx=(0, 8), pady=5)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.bind("<<TreeviewSelect>>", self.select_record)
        self.tree.tag_configure(
            "low_stock", background="#7F1D1D", foreground="#FEE2E2"
        )
        self.status_label = ctk.CTkLabel(
            table_frame, text="Ready", text_color="#67E8F9"
        )
        self.status_label.grid(row=2, column=0, sticky="w", padx=10, pady=4)
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview", background="#172033", foreground="#E2E8F0",
            fieldbackground="#172033", rowheight=32, font=("Arial", 10)
        )
        style.configure(
            "Treeview.Heading", background="#4F46E5",
            foreground="white", font=("Arial", 10, "bold"), padding=8
        )
        style.map("Treeview", background=[("selected", "#2563EB")])
    def read_form(self):
        product_id = self.id_entry.get().strip()
        name = self.name_entry.get().strip()
        category = self.category_box.get().strip()
        price_text = self.price_entry.get().strip()
        quantity_text = self.quantity_entry.get().strip()
        unit = self.unit_box.get().strip()
        supplier = self.supplier_entry.get().strip()
        if not all([product_id, name, category, price_text,
                    quantity_text, unit, supplier]):
            messagebox.showwarning(
                "Missing information", "Please fill in all fields."
            )
            return None
        try:
            price = float(price_text)
            quantity = int(quantity_text)
            if price < 0 or quantity < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid input",
                "Price must be a non-negative number and quantity "
                "must be a non-negative whole number."
            )
            return None
        return product_id, name, category, price, quantity, unit, supplier
    def add(self):
        product = self.read_form()
        if product is None:
            return
        if code_exists(product[0]):
            messagebox.showerror(
                "Duplicate ID", "This Product ID already exists."
            )
            return
        if name_exists(product[1], product[6]):
            messagebox.showerror(
                "Duplicate product",
                "This product name already exists for this supplier."
            )
            return
        try:
            add_product(product)
            messagebox.showinfo("Success", "Product added successfully.")
            self.clear_form()
            self.refresh_table()
            self.refresh_dashboard()
            self.status_label.configure(text="Product added successfully.")
        except sqlite3.Error as error:
            messagebox.showerror("Database error", str(error))
    def update(self):
        product = self.read_form()
        if product is None:
            return
        if not self.selected_product_id:
            messagebox.showwarning(
                "Select a product", "Select a product before updating."
            )
            return
        if product[0].lower() != self.selected_product_id.lower():
            messagebox.showerror(
                "ID cannot change",
                "Keep the selected Product ID unchanged when updating."
            )
            return
        if name_exists(product[1], product[6], self.selected_product_id):
            messagebox.showerror(
                "Duplicate product",
                "This product name already exists for this supplier."
            )
            return
        count = update_product(
            self.selected_product_id, product[1], product[2],
            product[3], product[4], product[5], product[6]
        )
        if count:
            messagebox.showinfo("Success", "Product updated successfully.")
            self.clear_form()
            self.refresh_table()
            self.refresh_dashboard()
            self.status_label.configure(text="Product updated successfully.")
        else:
            messagebox.showwarning("Not found", "Product was not found.")
    def delete(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning(
                "Select products", "Select one or more products to delete."
            )
            return
        product_ids = [self.tree.item(item, "values")[0] for item in selected]
        confirm = messagebox.askyesno(
            "Confirm deletion",
            f"Are you sure you want to delete {len(product_ids)} selected product(s)?"
        )
        if confirm:
            try:
                count = delete_products(product_ids)
                self.clear_form()
                self.refresh_table()
                self.refresh_dashboard()
                self.status_label.configure(
                    text=f"{count} product(s) deleted."
                )
            except sqlite3.Error as error:
                messagebox.showerror("Database error", str(error))
    def search(self):
        term = self.search_entry.get().strip()
        if not term:
            messagebox.showwarning("Search", "Enter something to search.")
            return
        rows = get_products(term)
        self.fill_table(rows)
        self.status_label.configure(text=f"{len(rows)} matching product(s).")
        if not rows:
            messagebox.showinfo("No results", "No matching product was found.")
    def refresh_table(self):
        products = get_all_products()
        self.fill_table(products)
        self.status_label.configure(
            text="Showing " + str(len(products)) + " product(s)."
        )
    def fill_table(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for product_id, name, category, price, quantity, unit, supplier in rows:
            stock_value = price * quantity
            tags = ()
            if quantity <= LOW_STOCK_LIMIT:
                tags = ("low_stock",)
            self.tree.insert(
                "", "end",
                values=(
                    product_id, name, category, quantity, unit,
                    f"{price:.2f}", supplier, f"{stock_value:.2f}"
                ),
                tags=tags
            )
    def select_record(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return
        # Fill the form from the first selected row.
        values = self.tree.item(selected[0], "values")
        self.selected_product_id = values[0]
        self.set_entry(self.id_entry, values[0])
        self.set_entry(self.name_entry, values[1])
        self.category_box.set(values[2])
        self.set_entry(self.quantity_entry, values[3])
        self.unit_box.set(values[4])
        self.set_entry(self.price_entry, values[5])
        self.set_entry(self.supplier_entry, values[6])
    @staticmethod
    def set_entry(entry, value):
        entry.delete(0, "end")
        entry.insert(0, value)
    def clear_form(self):
        entries = [
            self.id_entry, self.name_entry, self.price_entry,
            self.quantity_entry, self.supplier_entry
        ]
        for entry in entries:
            entry.delete(0, tk.END)
        self.category_box.set(CATEGORIES[0])
        self.unit_box.set(UNITS[0])
        self.selected_product_id = None
        if hasattr(self, "tree"):
            for item in self.tree.selection():
                self.tree.selection_remove(item)
    def refresh_dashboard(self):
        if not hasattr(self, "stats_frame"):
            return
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
        products = get_all_products()
        total_products = len(products)
        total_quantity = sum(row[4] for row in products)
        low_stock = sum(1 for row in products if row[4] <= LOW_STOCK_LIMIT)
        total_value = sum(row[3] * row[4] for row in products)
        stats = [
            ("Total Products", str(total_products)),
            ("Total Stock", str(total_quantity)),
            ("Low Stock (10 or less)", str(low_stock)),
            ("Stock Value", f"{total_value:,.2f} Birr")
        ]
        card_colors = ["#1D4ED8", "#0E7490", "#B45309", "#6D28D9"]
        for col, (title, value) in enumerate(stats):
            card = ctk.CTkFrame(
                self.stats_frame, height=100, corner_radius=14,
                fg_color=card_colors[col], border_width=1,
                border_color="#64748B"
            )
            card.grid(row=0, column=col, padx=6, pady=6, sticky="ew")
            card.grid_propagate(False)
            ctk.CTkLabel(
                card, text=title, font=("Arial", 11, "bold"),
                text_color="#DBEAFE"
            ).pack(pady=(15, 5))
            ctk.CTkLabel(
                card, text=value, font=("Arial", 19, "bold"),
                text_color="#FFFFFF"
            ).pack(pady=(0, 12))
    def show_dashboard(self):
        self.page_title.configure(text="Inventory Dashboard")
        self.refresh_dashboard()
    def show_products(self):
        self.page_title.configure(text="Product Management")
        self.refresh_table()
if __name__ == "__main__":
    app = InventoryApp()
    app.mainloop()
