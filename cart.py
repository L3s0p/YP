import tkinter as tk
from tkinter import messagebox


class CartMixin:

    def cart_screen(self):
        self.clear()
        self.header("Корзина")

        frame = self.create_scrollable()

        self.cursor.execute("""
            SELECT products.name, products.price, cart.quantity, products.id
            FROM cart
            JOIN products ON cart.product_id = products.id
            WHERE cart.user_id=?
        """, (self.user_id,))

        items = self.cursor.fetchall()

        self.total = 0

        if not items:
            tk.Label(frame, text="Тут ничего нет(", font=("Arial", 18), fg="gray" ).pack(pady=100)
            return

        for name, price, qty, pid in items:

            qty = qty or 1
            price = price or 0

            item_total = float(price) * int(qty)
            self.total += item_total

            card = tk.Frame(frame, bg="white", highlightthickness=1, highlightbackground="#ddd", padx=15, pady=10 )
            card.pack(fill="x", padx=10, pady=5)

            tk.Label(card, text=name, font=("Arial", 14, "bold"), bg="white" ).pack(anchor="w")

            tk.Label(card, text=f"{price:.2f} ₽ × {qty} = {item_total:.2f} ₽", bg="white" ).pack(anchor="w")

            btns = tk.Frame(card, bg="white")
            btns.pack(anchor="e")

            tk.Button(btns, text="-", command=lambda p=pid: self.decrease_qty(p)).pack(side="left", padx=2)
            tk.Button(btns, text="+", command=lambda p=pid: self.increase_qty(p)).pack(side="left", padx=2)
            tk.Button(btns, text="del", command=lambda p=pid: self.remove_item(p)).pack(side="left", padx=2)

        tk.Label(frame, text=f"Итого: {self.total:.2f} ₽", font=("Arial", 16, "bold") ).pack(pady=20)

        tk.Button(frame, text="Оплатить", bg="#43a047", fg="white", command=self.payment_screen ).pack(pady=10)

    def increase_qty(self, product_id):
        self.cursor.execute("""
            UPDATE cart
            SET quantity = COALESCE(quantity, 1) + 1
            WHERE user_id=? AND product_id=?
        """, (self.user_id, product_id))

        self.conn.commit()
        self.cart_screen()

    def decrease_qty(self, product_id):
        self.cursor.execute("""
            SELECT quantity FROM cart
            WHERE user_id=? AND product_id=?
        """, (self.user_id, product_id))

        qty = self.cursor.fetchone()

        if qty:
            qty = qty[0] or 1

            if qty <= 1:
                self.remove_item(product_id)
                return

            self.cursor.execute("""
                UPDATE cart
                SET quantity = quantity - 1
                WHERE user_id=? AND product_id=?
            """, (self.user_id, product_id))

            self.conn.commit()

        self.cart_screen()

    def remove_item(self, product_id):
        self.cursor.execute("""
            DELETE FROM cart
            WHERE user_id=? AND product_id=?
        """, (self.user_id, product_id))

        self.conn.commit()
        self.cart_screen()