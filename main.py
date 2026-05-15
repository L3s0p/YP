import tkinter as tk
from auth import AuthMixin
from products import ProductsMixin
from cart import CartMixin
from orders import OrdersMixin
from reviews import ReviewsMixin
from ui_utils import UIMixin
from payment import PaymentMixin
from admin_panel import AdminPanel
from courier_panel import CourierPanel
from notifications import NotificationsMixin
import sqlite3

class ShopApp(
    AuthMixin,
    ProductsMixin,
    CartMixin,
    OrdersMixin,
    ReviewsMixin,  
    UIMixin,
    PaymentMixin,
    AdminPanel,
    CourierPanel,
    NotificationsMixin
):

    def __init__(self, root):
        self.root = root
        self.root.title("Рыболовный магазин Lещь")
        self.root.geometry("1100x700")

        self.conn = sqlite3.connect("shop.db")
        self.cursor = self.conn.cursor()

        self.user_id = None
        self.total = 0
        self.search_value = ""
        self.is_admin = 0
        self.is_courier = 0
        self.init_courier_fields()

        self.login_screen()

    def init_courier_fields(self):
        try:
            self.cursor.execute("ALTER TABLE users ADD COLUMN on_shift INTEGER DEFAULT 0")
        except:
            pass

        try:
            self.cursor.execute("ALTER TABLE users ADD COLUMN shift_start TEXT")
        except:
            pass

        self.conn.commit()

    def status_color(self, status):
        if status == "paid":
            return "orange"
        elif status == "shipped":
            return "blue"
        elif status == "completed":
            return "green"
        else:
            return "black"

root = tk.Tk()
app = ShopApp(root)
root.mainloop()