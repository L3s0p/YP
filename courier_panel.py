import tkinter as tk
from tkinter import messagebox


class CourierPanel:
    def courier_screen(self):
        self.clear()
        self.header("Курьер")

        frame = self.create_scrollable()

        status = "На смене" if self.is_on_shift() else "Не на смене"

        tk.Label(frame, text=status, font=("Arial", 12, "bold") ).pack(pady=5)

        tk.Label(frame, text="Курьер", font=("Arial", 18, "bold") ).pack(pady=20)

        tk.Button(frame, text="Доступные заказы", command=self.available_orders_screen).pack(pady=10)
        tk.Button(frame, text="Мои доставки", command=self.courier_orders_screen).pack(pady=10)
        tk.Button(frame, text="Получка", command=self.salary_screen).pack(pady=10)

    def is_on_shift(self):
        self.cursor.execute("SELECT on_shift FROM users WHERE id=?", (self.user_id,))
        res = self.cursor.fetchone()
        return res and res[0] == 1

    def available_orders_screen(self):
        self.clear()
        self.header("Доступные заказы")

        if not self.is_on_shift():
            messagebox.showerror("Ошибка", "Вы не на смене!")
            self.courier_screen()
            return

        frame = self.create_scrollable()

        self.cursor.execute("""
            SELECT id, total_price
            FROM orders
            WHERE status='paid' AND courier_id IS NULL
            ORDER BY id DESC
        """)

        orders = self.cursor.fetchall()

        if not orders:
            tk.Label(frame, text="Нет доступных заказов").pack(pady=50)
            tk.Button(frame, text="Назад", command=self.courier_screen).pack()
            return

        for oid, total in orders:
            card = tk.Frame(frame, bd=1, relief="solid", padx=10, pady=10)
            card.pack(fill="x", padx=10, pady=5)

            tk.Label(card, text=f"Заказ #{oid}", font=("Arial", 12, "bold")).pack(anchor="w")
            tk.Label(card, text=f"{total} ₽").pack(anchor="w")

            tk.Button(card, text="Взять заказ", bg="#43a047", fg="white", command=lambda o=oid: self.take_order(o) ).pack(anchor="e")

        tk.Button(frame, text="Назад", command=self.courier_screen).pack(pady=20)

    def take_order(self, order_id):
        if not self.is_on_shift():
            messagebox.showerror("Ошибка", "Вы не на смене!")
            return

        self.cursor.execute("""
            UPDATE orders
            SET status='shipped', courier_id=?
            WHERE id=? AND courier_id IS NULL
        """, (self.user_id, order_id))

        self.conn.commit()

        messagebox.showinfo("OK", f"Заказ #{order_id} закреплён за вами")
        self.available_orders_screen()

    def courier_orders_screen(self):
        self.clear()
        self.header("Мои доставки")

        frame = self.create_scrollable()

        self.cursor.execute("""
            SELECT id, total_price
            FROM orders
            WHERE status='shipped' AND courier_id=?
            ORDER BY id DESC
        """, (self.user_id,))

        orders = self.cursor.fetchall()

        if not orders:
            tk.Label(frame, text="Нет заказов в доставке").pack(pady=50)
            tk.Button(frame, text="Назад", command=self.courier_screen).pack()
            return

        for oid, total in orders:
            card = tk.Frame(frame, bd=1, relief="solid", padx=10, pady=10)
            card.pack(fill="x", padx=10, pady=5)

            tk.Label(card, text=f"Заказ #{oid}", font=("Arial", 12, "bold")).pack(anchor="w")
            tk.Label(card, text=f"{total} ₽").pack(anchor="w")

            tk.Button(card, text="Доставлено", bg="#1976d2", fg="white", command=lambda o=oid: self.complete_delivery(o) ).pack(anchor="e")

        tk.Button(frame, text="Назад", command=self.courier_screen).pack(pady=20)

    def complete_delivery(self, order_id):
        self.cursor.execute("SELECT user_id FROM orders WHERE id=?", (order_id,))
        result = self.cursor.fetchone()

        if not result:
            return

        user_id = result[0]

        self.cursor.execute("""
            UPDATE orders
            SET status='completed'
            WHERE id=?
        """, (order_id,))

        self.conn.commit()

        self.create_notification(user_id, f"Ваш заказ #{order_id} доставлен!", order_id )

        messagebox.showinfo("OK", f"Заказ #{order_id} доставлен")
        self.courier_orders_screen()

    def salary_screen(self):
        self.clear()
        self.header("Получка")

        frame = self.create_scrollable()

        self.cursor.execute("""
            SELECT id, total_price
            FROM orders
            WHERE status='completed' AND courier_id=?
        """, (self.user_id,))

        orders = self.cursor.fetchall()

        total_salary = 0

        if not orders:
            tk.Label(frame, text="Нет завершённых заказов").pack(pady=50)
            tk.Button(frame, text="Назад", command=self.courier_screen).pack()
            return

        for oid, total in orders:
            salary = total * 0.10
            total_salary += salary

            card = tk.Frame(frame, bd=1, relief="solid", padx=10, pady=10)
            card.pack(fill="x", padx=10, pady=5)

            tk.Label(card, text=f"Заказ #{oid}", font=("Arial", 12, "bold")).pack(anchor="w")
            tk.Label(card, text=f"{total} ₽ → +{salary:.2f} ₽").pack(anchor="w")

        tk.Label(frame, text=f" Итого: {total_salary:.2f} ₽", font=("Arial", 16, "bold") ).pack(pady=20)

        tk.Button(frame, text="Назад", command=self.courier_screen).pack()