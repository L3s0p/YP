import tkinter as tk
from tkinter import messagebox
from fake_payment_api import FakeStripeAPI
import threading


class PaymentMixin:
    def create_placeholder(self, entry, text, is_password=False):
        def on_focus_in(e):
            if entry.get() == text:
                entry.delete(0, tk.END)
                if is_password:
                    entry.config(show="*")
                entry.config(fg="black")

        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, text)
                entry.config(fg="gray")
                if is_password:
                    entry.config(show="")

        entry.insert(0, text)
        entry.config(fg="gray")

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    def payment_screen(self):
        self.clear()
        self.header("Lещь pay")

        frame = self.create_scrollable()
        frame.configure(bg="#eef1f5")

        card = tk.Frame(frame, bg="white", bd=0, highlightthickness=0 )
        card.pack(padx=80, pady=40, fill="x")

        tk.Label(card, text="💳 Оплата картой", font=("Arial", 18, "bold"), bg="white" ).pack(pady=(20, 10))

        tk.Label(card, text="Введите данные вашей карты", font=("Arial", 10), fg="gray", bg="white" ).pack(pady=(0, 15))


        def styled_entry(parent):
            entry = tk.Entry(parent, font=("Arial", 12), bd=0, highlightthickness=1, highlightbackground="#ccc", highlightcolor="#4CAF50" )
            entry.pack(pady=8, padx=25, fill="x", ipady=8)
            return entry

        self.card_number = styled_entry(card)
        self.create_placeholder(self.card_number, "Номер карты")

        self.card_date = styled_entry(card)
        self.create_placeholder(self.card_date, "MM/YY")

        self.card_cvv = styled_entry(card)
        self.create_placeholder(self.card_cvv, "CVV", is_password=True)

        tk.Label(card, text="Итого", font=("Arial", 10), fg="gray", bg="white" ).pack(pady=(15, 0))

        tk.Label(card, text=f"{self.total:.2f} ₽", font=("Arial", 16, "bold"), fg="#2e7d32", bg="white" ).pack(pady=(0, 15))

        pay_btn = tk.Button(card, text="Оплатить", bg="#43a047", fg="white", font=("Arial", 12, "bold"), bd=0, cursor="hand2", command=self.process_payment )
        pay_btn.pack(pady=20, padx=25, fill="x", ipady=10)

        def on_enter(e):
            pay_btn.config(bg="#388e3c")

        def on_leave(e):
            pay_btn.config(bg="#43a047")

        pay_btn.bind("<Enter>", on_enter)
        pay_btn.bind("<Leave>", on_leave)

    def process_payment(self):
        number = self.card_number.get().strip()
        date = self.card_date.get().strip()
        cvv = self.card_cvv.get().strip()

        if number == "Номер карты" or date == "MM/YY" or cvv == "CVV":
            messagebox.showerror("Ошибка", "Введите данные карты")
            return

        threading.Thread(target=self.run_payment, args=(number, date, cvv), daemon=True).start()

    def run_payment(self, number, date, cvv):
        token_data = FakeStripeAPI.create_token(number, date, cvv)

        if not token_data["success"]:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", token_data["error"]))
            return

        charge = FakeStripeAPI.charge(token_data["token"], self.total)

        if not charge["success"]:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", charge["error"]))
            return

        self.root.after(0, self.complete_payment)

    def complete_payment(self):
        self.cursor.execute("""
            INSERT INTO orders (user_id, total_price, status, created_at, delivery_type)
            VALUES (?, ?, 'paid', datetime('now'), 'delivery')
        """, (self.user_id, self.total))

        order_id = self.cursor.lastrowid

        self.cursor.execute("DELETE FROM cart WHERE user_id=?", (self.user_id,))
        self.conn.commit()

        messagebox.showinfo("Успешно", f"Оплата прошла!\nЗаказ #{order_id} ожидает курьера")

        self.orders_screen()

    def review_after_order(self, order_id):

        self.clear()
        self.header("Оставить отзыв")

        frame = tk.Frame(self.root, bg="#f5f5f5")
        frame.pack(fill="both", expand=True)

        card = tk.Frame(frame, bg="white", padx=20, pady=20)
        card.pack(pady=40)

        tk.Label(
            card,
            text=f"Отзыв к заказу #{order_id}",
            font=("Arial", 16, "bold"),
            bg="white"
        ).pack(pady=(0, 15))

        self.selected_rating = 5
        stars_frame = tk.Frame(card, bg="white")
        stars_frame.pack(pady=10)

        self.stars = []

        def set_rating(rating):
            self.selected_rating = rating
            update_stars()

        def update_stars():
            for i, star in enumerate(self.stars, start=1):
                if i <= self.selected_rating:
                    star.config(text="⭐", fg="gold")
                else:
                    star.config(text="☆", fg="gray")

        for i in range(1, 6):
            lbl = tk.Label(stars_frame, text="☆", font=("Arial", 28), bg="white", cursor="hand2" )
            lbl.pack(side="left", padx=2)
            lbl.bind("<Button-1>", lambda e, r=i: set_rating(r))
            self.stars.append(lbl)

        update_stars()

        tk.Label(card, text="Комментарий:", bg="white").pack(pady=(15, 5))

        text_entry = tk.Text(card, width=40, height=5)
        text_entry.pack()

        def send_review():
            text = text_entry.get("1.0", "end").strip()

            if not text:
                messagebox.showerror("Ошибка", "Введите текст")
                return

            self.cursor.execute("""
                INSERT INTO reviews (user_id, rating, text, order_id)
                VALUES (?, ?, ?, ?)
            """, (self.user_id, self.selected_rating, text, order_id))

            self.conn.commit()

            messagebox.showinfo("Готово", "Молодец")
            self.orders_screen()

        tk.Button(card, text="Отправить", bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), command=send_review ).pack(pady=15)