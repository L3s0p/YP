import tkinter as tk
from tkinter import messagebox


class AdminPanel:

    def admin_screen(self):
        self.clear()
        self.header("Админ")

        frame = self.create_scrollable()

        tk.Label(frame, text="Админ панель", font=("Arial", 18, "bold") ).pack(pady=20)

        tk.Button(frame, text="Добавить товар", command=self.add_product_screen ).pack(pady=10)

        tk.Button(frame, text="Все заказы", command=self.all_orders_screen ).pack(pady=10)

        tk.Button(frame, text="Курьеры", command=self.couriers_screen ).pack(pady=10)

    def couriers_screen(self):
        self.clear()
        self.header("Курьеры")

        frame = self.create_scrollable()

        self.cursor.execute("""
            SELECT id, username, on_shift
            FROM users
            WHERE is_courier=1
        """)

        couriers = self.cursor.fetchall()

        for user_id, username, on_shift in couriers:
            card = tk.Frame(frame, bd=1, relief="solid", padx=10, pady=10)
            card.pack(fill="x", padx=10, pady=5)

            status = "На смене" if on_shift else "Не на смене"

            tk.Label(card, text=username, font=("Arial", 14)).pack(anchor="w")
            tk.Label(card, text=status).pack(anchor="w")

            tk.Button(card, text="Вкл/Выкл смену", command=lambda cid=user_id, s=on_shift: self.toggle_shift(cid, s) ).pack(anchor="e")

        tk.Button(frame, text="Назад", command=self.admin_screen).pack(pady=20)

    def toggle_shift(self, courier_id, current_status):
        if current_status == 1:
            self.cursor.execute("""
                UPDATE users
                SET on_shift=0
                WHERE id=?
            """, (courier_id,))
        else:
            self.cursor.execute("""
                UPDATE users
                SET on_shift=1
                WHERE id=?
            """, (courier_id,))

        self.conn.commit()
        self.couriers_screen()

    def add_product_screen(self):
        self.clear()
        self.header("Добавить товар")

        frame = tk.Frame(self.root)
        frame.pack(pady=50)

        tk.Label(frame, text="Название").pack()
        name = tk.Entry(frame)
        name.pack()

        tk.Label(frame, text="Цена").pack()
        price = tk.Entry(frame)
        price.pack()

        def save():
            n = name.get()
            p = price.get()

            if not n or not p:
                messagebox.showerror("Ошибка", "Заполни все поля")
                return

            try:
                p = float(p)
            except:
                messagebox.showerror("Ошибка", "Цена должна быть числом")
                return

            self.cursor.execute(
                "INSERT INTO products (name, price) VALUES (?, ?)",
                (n, p)
            )
            self.conn.commit()

            messagebox.showinfo("OK", "Товар добавлен")
            self.admin_screen()

        tk.Button(frame, text="Сохранить", command=save).pack(pady=10)
        tk.Button(frame, text="Назад", command=self.admin_screen).pack()

    def all_orders_screen(self):
        self.clear()
        self.header("Все заказы")

        frame = self.create_scrollable()

        self.cursor.execute("""
            SELECT id, user_id, total_price, status
            FROM orders
            ORDER BY id DESC
        """)

        orders = self.cursor.fetchall()

        if not orders:
            tk.Label(frame, text="Нет заказов").pack(pady=50)
            tk.Button(frame, text="Назад", command=self.admin_screen).pack()
            return

        for oid, uid, total, status in orders:
            card = tk.Frame(frame, bd=1, relief="solid", padx=10, pady=10)
            card.pack(fill="x", padx=10, pady=5)

            tk.Label(card, text=f"Заказ #{oid} | Пользователь {uid}", font=("Arial", 12, "bold") ).pack(anchor="w")

            tk.Label(card, text=f"{total} ₽ | Статус: {status}" ).pack(anchor="w")

            status_var = tk.StringVar(value=status)

            options = ["paid", "shipped", "delivered", "returned", "completed"]

            tk.OptionMenu(card, status_var, *options).pack(anchor="w", pady=5)

            tk.Button(card, text="Сохранить статус", bg="#1976d2", fg="white", command=lambda o=oid, var=status_var: self.update_order_status(o, var.get()) ).pack(anchor="e")

        tk.Button(frame, text="Назад", command=self.admin_screen).pack(pady=20)

    def update_order_status(self, order_id, new_status):
        self.cursor.execute("""
            UPDATE orders
            SET status=?
            WHERE id=?
        """, (new_status, order_id))

        self.conn.commit()

        messagebox.showinfo("OK", f"Статус заказа #{order_id} обновлён")
        self.all_orders_screen()