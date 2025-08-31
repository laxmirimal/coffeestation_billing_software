import tkinter as tk
from tkinter import ttk, messagebox
from reportlab.pdfgen import canvas
from datetime import datetime
import os
import platform
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SALES_DIR = os.path.join(BASE_DIR, "sales")
os.makedirs(SALES_DIR, exist_ok=True)

TOTAL_SALES_DIR = os.path.join(BASE_DIR, "total_sales")
os.makedirs(TOTAL_SALES_DIR, exist_ok=True)
SALES_JSON_FILE = os.path.join(TOTAL_SALES_DIR, f"{datetime.now().strftime('%Y-%m-%d')}.json")

USERNAME = "admin@gmail.com"
PASSWORD = "admin@123"
BILL_COUNTER_FILE = "bill_no.txt"

ITEM_PRICES = {
    "Plain Lassi": 65, "Sweet Lassi": 85, "Flavour Lassi": 115,
    "Coke": 60, "Fanta": 60, "Sprite": 60,
    "Chocolate Bubble Tea": 190, "Vanilla Bubble Tea": 190, "Strawberry Bubble Tea": 190,
    "Extreme": 130, "Redbull": 250,
    "Mint Lemonade": 155, "Blue Lagoon": 155, "Virgin Mojito": 155,
    "Strawberry": 155, "Blueberry": 155,
    "Milk Shake": 180, "Oreo Shake": 180,
    "Espresso": 80, "Doppio": 100, "Ice Americano": 100, "Flavour Americano": 130,
    "Ice Latte": 130, "Flavour Latte": 165,
    "Cafe Latte": 110, "Flavour Cafe Latte": 130,
    "Cappuccino": 110, "Flavour Cappuccino": 130,
    "Ice Cappuccino": 130, "Flavour Ice Cappuccino": 165,
    "Cafe Mocha": 150, "Chocolate Mocha": 150,
    "Milk Coffee": 100, "Ice Milk Coffee": 120,
    "Hot Lemon with Honey": 80,
    "Single Lungo": 80, "Double Lungo": 100,
    "Blended Coffee with Vanilla Ice-Cream": 155,
    "Frappe": 160, "Strawberry Frappe": 190, "Vanilla Frappe": 190, "Chocolate Frappe": 190,
    "Blended Caramel Mocha": 170, "Blended Chocolate Mocha": 170,
    "Ice Tea": 130,
    "Hookah": 300,
    "Surya Red/White": 25,
    "Shikhar Ice": 20
}
ITEMS = list(ITEM_PRICES.keys())

def get_next_bill_no():
    if os.path.exists(BILL_COUNTER_FILE):
        with open(BILL_COUNTER_FILE, "r") as f:
            content = f.read().strip()
            last_no = int(content) if content else 1000
    else:
        last_no = 1000
    new_no = last_no + 1
    with open(BILL_COUNTER_FILE, "w") as f:
        f.write(str(new_no))
    return new_no

def save_pdf(bill_no, items, total, payment_method, cash_received, cash_returned):
    filename = f"bill_{bill_no}.pdf"
    file_path = os.path.join(SALES_DIR, filename)
    c = canvas.Canvas(file_path)

    c.setFont("Helvetica-Bold", 20)
    c.drawString(200, 800, "☕ COFFEE STATION ☕")
    c.setFont("Helvetica", 12)
    c.drawString(50, 780, "Address: Pathari 3, Morang")
    c.drawString(50, 765, "Pan No: 3305691")
    c.drawString(50, 750, "Phone: +977-9804907539")
    c.drawString(50, 735, f"Bill No: {bill_no}")
    c.drawString(50, 720, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    y = 700
    c.line(50, y, 550, y)
    y -= 15
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Item")
    c.drawString(250, y, "Qty")
    c.drawString(350, y, "Price")
    c.drawString(450, y, "Total")

    y -= 20
    c.setFont("Helvetica", 12)
    for item, qty, price in items:
        total_price = float(price) * int(qty)
        c.drawString(50, y, item)
        c.drawString(250, y, str(qty))
        c.drawString(350, y, f"Rs. {price:.2f}")
        c.drawString(450, y, f"Rs. {total_price:.2f}")
        y -= 20

    c.line(50, y, 550, y)
    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(350, y, "Total:")
    c.drawString(450, y, f"Rs. {total:.2f}")
    y -= 30
    c.setFont("Helvetica", 12)
    c.drawString(50, y, f"Payment Method: {payment_method}")
    y -= 20
    if payment_method.lower() == "cash":
        c.drawString(50, y, f"Cash Received: Rs. {cash_received:.2f}")
        y -= 20
        c.drawString(50, y, f"Cash Returned: Rs. {cash_returned:.2f}")
        y -= 20

    c.line(50, y, 550, y)
    y -= 30
    c.setFont("Helvetica-Oblique", 12)
    c.drawCentredString(300, y, "🙏 Thank you for visiting 😀 Come again!!!! 🙏")

    c.save()

    try:
        if platform.system() == "Windows":
            os.startfile(file_path)
        elif platform.system() == "Darwin":
            os.system(f"open '{file_path}'")
        else:
            os.system(f"xdg-open '{file_path}'")
    except Exception as e:
        print("Could not open PDF automatically:", e)

    return file_path

def record_sale(bill_no, amount, payment_method, cash_received, cash_returned):
    sales_data = []
    if os.path.exists(SALES_JSON_FILE):
        with open(SALES_JSON_FILE, "r") as f:
            sales_data = json.load(f)

    sale_entry = {
        "bill_no": bill_no,
        "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "amount": amount,
        "payment_method": payment_method
    }

    if payment_method.lower() == "cash":
        sale_entry["cash_received"] = cash_received
        sale_entry["cash_returned"] = cash_returned

    sales_data.append(sale_entry)

    with open(SALES_JSON_FILE, "w") as f:
        json.dump(sales_data, f, indent=4)

class CoffeeShopApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Coffee Station Billing System")
        self.root.geometry("1000x750")
        self.root.configure(bg="#7acde0")

        self.bill_items = []
        self.total = 0
        self.bill_no = get_next_bill_no()

        style = ttk.Style()
        style.configure("Treeview", font=("Arial", 12), rowheight=28)
        style.configure("Treeview.Heading", font=("Arial", 14, "bold"))

        self.create_widgets()

    def create_widgets(self):
        header = tk.Label(self.root, text="☕ COFFEE STATION ☕", font=("Arial", 28, "bold"), fg="#3e3e3e", bg="#e8f0f2")
        header.pack(pady=20)

        form_frame = tk.Frame(self.root, bg="#ffffff", bd=2, relief="groove")
        form_frame.pack(pady=10, padx=20, fill="x")

        labels = ["Search:", "Item:", "Qty:", "Price:"]
        for i, text in enumerate(labels):
            tk.Label(form_frame, text=text, font=("Arial", 16, "bold"), bg="#ffffff").grid(row=0, column=i*2, padx=5, pady=10)

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(form_frame, textvariable=self.search_var, font=("Arial", 14,"bold"), width=15)
        self.search_entry.grid(row=0, column=1)
        self.search_entry.bind("<KeyRelease>", self.update_dropdown)

        self.product_var = tk.StringVar()
        self.item_dropdown = ttk.Combobox(form_frame, textvariable=self.product_var, values=ITEMS, state='readonly', width=20)
        self.item_dropdown.grid(row=0, column=3)
        self.item_dropdown.bind("<<ComboboxSelected>>", self.set_price)

        self.qty_var = tk.IntVar(value=1)
        tk.Entry(form_frame, textvariable=self.qty_var, font=("Arial", 14, "bold"), width=6).grid(row=0, column=5)

        self.price_var = tk.DoubleVar()
        tk.Entry(form_frame, textvariable=self.price_var, font=("Arial", 14,"bold"), width=10).grid(row=0, column=7)

        tk.Label(form_frame, text="Payment Method:", bg="#ffffff", font=("Arial", 12, "bold")).grid(row=1, column=0, padx=5)
        self.payment_method = tk.StringVar(value="Cash")
        payment_dropdown = ttk.Combobox(form_frame, textvariable=self.payment_method, values=["Cash", "Online Payment"], state="readonly", width=17)
        payment_dropdown.grid(row=1, column=1)

        tk.Label(form_frame, text="Cash Received:", bg="#ffffff", font=("Arial", 12, "bold")).grid(row=1, column=2)
        self.cash_received = tk.DoubleVar()
        self.cash_received.trace_add("write", lambda *args: self.update_cash_returned())
        tk.Entry(form_frame, textvariable=self.cash_received, font=("Arial", 12), width=10).grid(row=1, column=3)

        tk.Label(form_frame, text="Cash Returned:", bg="#ffffff", font=("Arial", 12, "bold")).grid(row=1, column=4)
        self.cash_returned = tk.DoubleVar()
        self.cash_returned_entry = tk.Entry(form_frame, textvariable=self.cash_returned, font=("Arial", 12), width=10, state='readonly')
        self.cash_returned_entry.grid(row=1, column=5)

        tk.Button(form_frame, text="Add", command=self.add_item, font=("Arial", 12, "bold"), bg="#4caf50", fg="white", width=8).grid(row=2, column=3, pady=10)
        tk.Button(form_frame, text="Delete", command=self.delete_item, font=("Arial", 12, "bold"), bg="#f44336", fg="white", width=8).grid(row=2, column=4, pady=10)
        tk.Button(form_frame, text="Save Bill", command=self.save_bill, font=("Arial", 12, "bold"), bg="#2196f3", fg="white", width=10).grid(row=2, column=5, pady=10)

        self.tree = ttk.Treeview(self.root, columns=("Item", "Qty", "Price", "Total"), show="headings", height=12)
        for col in ("Item", "Qty", "Price", "Total"):
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", stretch=True)
        self.tree.pack(padx=20, pady=10, fill="x")

        self.total_label = tk.Label(self.root, text="Total: Rs. 0", font=("Arial", 18, "bold"), bg="#e8f0f2", fg="#333")
        self.total_label.pack(pady=10)

    def update_cash_returned(self):
        if self.payment_method.get().lower() == "cash":
            try:
                received = self.cash_received.get()
                returned = received - self.total
                self.cash_returned.set(round(returned if returned >= 0 else 0, 2))
            except:
                self.cash_returned.set(0)

    def update_dropdown(self, event=None):
        search = self.search_var.get().lower()
        filtered = [item for item in ITEMS if search in item.lower()]
        self.item_dropdown['values'] = filtered

    def set_price(self, event=None):
        selected_item = self.product_var.get()
        if selected_item in ITEM_PRICES:
            self.price_var.set(ITEM_PRICES[selected_item])

    def add_item(self):
        item = self.product_var.get()
        qty = self.qty_var.get()
        price = self.price_var.get()
        if item not in ITEM_PRICES or qty <= 0 or price <= 0:
            messagebox.showerror("Invalid Entry", "Please enter valid item, quantity, and price.")
            return
        total_price = qty * price
        self.total += total_price
        self.bill_items.append((item, qty, price))
        self.tree.insert("", "end", values=(item, qty, price, total_price))
        self.total_label.config(text=f"Total: Rs. {self.total:.2f}")
        self.update_cash_returned()

    def delete_item(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Please select an item to delete.")
            return
        for item in selected:
            values = self.tree.item(item)['values']
            self.total -= float(values[3])
            self.tree.delete(item)
            self.bill_items.remove((values[0], int(values[1]), float(values[2])))
        self.total_label.config(text=f"Total: Rs. {self.total:.2f}")
        self.update_cash_returned()

    def save_bill(self):
        if not self.bill_items:
            messagebox.showwarning("No Items", "No items in the bill to save.")
            return
        method = self.payment_method.get()
        cash_received = self.cash_received.get() if method.lower() == "cash" else 0
        cash_returned = self.cash_returned.get() if method.lower() == "cash" else 0

        filepath = save_pdf(self.bill_no, self.bill_items, self.total, method, cash_received, cash_returned)
        record_sale(self.bill_no, self.total, method, cash_received, cash_returned)
        messagebox.showinfo("Saved", f"Bill saved to: {filepath}")
        self.bill_no = get_next_bill_no()
        self.reset()

    def reset(self):
        self.bill_items.clear()
        self.total = 0
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.total_label.config(text="Total: Rs. 0")
        self.cash_received.set(0)
        self.cash_returned.set(0)
        self.payment_method.set("Cash")

def login_screen():
    def check_login():
        if username_var.get() == USERNAME and password_var.get() == PASSWORD:
            login_root.destroy()
            main_screen()
        else:
            messagebox.showerror("Login Failed", "Incorrect credentials.")

    login_root = tk.Tk()
    login_root.title("Login")
    login_root.geometry("300x200")
    login_root.configure(bg="#f1f1f1")

    username_var = tk.StringVar()
    password_var = tk.StringVar()

    tk.Label(login_root, text="Username", bg="#f1f1f1", font=("Arial", 12)).pack(pady=5)
    tk.Entry(login_root, textvariable=username_var, font=("Arial", 12)).pack()
    tk.Label(login_root, text="Password", bg="#f1f1f1", font=("Arial", 12)).pack(pady=5)
    tk.Entry(login_root, textvariable=password_var, show="*", font=("Arial", 12)).pack()
    tk.Button(login_root, text="Login", command=check_login, bg="#4caf50", fg="white", font=("Arial", 12), width=10).pack(pady=15)

    login_root.mainloop()

def main_screen():
    root = tk.Tk()
    app = CoffeeShopApp(root)
    root.mainloop()

if __name__ == "__main__":
    login_screen()
