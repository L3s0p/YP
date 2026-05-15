import tkinter as tk
from tkinter import messagebox
import time


class OrdersMixin:

    def clear_cart(self):
        self.cursor.execute("DELETE FROM cart WHERE user_id=?", (self.user_id,))
        self.conn.commit()
        self.cart_screen()

    def notify_delay(self, order_id):
        time.sleep(5)
        self.root.after(0, lambda: self.notify(order_id))

    def notify(self, order_id):
        result = messagebox.askquestion(
            "Заказ готов",
            "Ваш заказ готов!\nХотите оставить отзыв?"
        )

        if result == "yes":
            self.review_required(order_id)
        else:
            self.main_screen()

    def orders_screen(self):
        self.clear()
        self.header("Заказы")

        frame = self.create_scrollable()
        frame.configure(bg="#eef1f5")

        self.cursor.execute("""
            SELECT id, total_price, status, created_at, delivery_type
            FROM orders
            WHERE user_id=?
            ORDER BY id DESC
        """, (self.user_id,))

        orders = self.cursor.fetchall()

        if not orders:
            tk.Label(frame, text="Тут пусто("\
                 "\nБыстрее исправляй!", font=("Arial", 18), bg="#eef1f5", fg="gray" ).pack(pady=100)
            return

        for oid, total, status, date, delivery_type in orders:

            card = tk.Frame(frame, bg="white", highlightthickness=1, highlightbackground="#ddd" )
            card.pack(fill="x", padx=20, pady=10)

            top = tk.Frame(card, bg="white")
            top.pack(fill="x", padx=15, pady=10)

            tk.Label(top, text=f"Заказ #{oid}", font=("Arial", 14, "bold"), bg="white" ).pack(side="left")

            tk.Label(top, text=self.translate_status(status), fg=self.status_color(status), bg="white", font=("Arial", 11, "bold") ).pack(side="right")

            middle = tk.Frame(card, bg="white")
            middle.pack(fill="x", padx=15)

            tk.Label(middle, text=f"{total} ₽", font=("Arial", 13), bg="white" ).pack(anchor="w")

            delivery_text = "Доставка" if delivery_type == "delivery" else "Самовывоз"

            tk.Label(middle, text=delivery_text, fg="gray", bg="white" ).pack(anchor="w")

            tk.Label(middle, text=date, fg="gray", font=("Arial", 9), bg="white" ).pack(anchor="w")

            if status not in ("complited", "returned"):

                tk.Button(card, text="Вернуть", bg="#ff7043", fg="white", bd=0, command=lambda o=oid: self.make_return(o) ).pack(anchor="e", padx=15, pady=10)

    def make_return(self, order_id):
        self.cursor.execute(
            "SELECT status FROM orders WHERE id=?",
            (order_id,)
        )
        result = self.cursor.fetchone()

        if not result:
            return

        status = result[0]

        if status in ("completed", "returned"):
            messagebox.showerror(
                "Ошибка",
                "Этот заказ уже завершён и не подлежит возврату"
            )
            return

        confirm = messagebox.askyesno(
            "Подтверждение",
            f"Вернуть заказ #{order_id}?"
        )

        if not confirm:
            return

        self.cursor.execute("""
            UPDATE orders
            SET status='returned'
            WHERE id=?
        """, (order_id,))

        self.conn.commit()

        messagebox.showinfo("OK", f"Заказ #{order_id} возвращён")

        self.orders_screen()