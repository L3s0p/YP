import tkinter as tk
from tkinter import messagebox


class ReviewsMixin:

    def reviews_screen(self):
        self.clear()
        self.header("Отзывы")

        container = self.create_scrollable()

        self.cursor.execute("""
            SELECT reviews.id, users.username, rating, text, reviews.order_id, reviews.user_id
            FROM reviews
            JOIN users ON reviews.user_id = users.id
            ORDER BY reviews.id DESC
        """)

        reviews = self.cursor.fetchall()

        if not reviews:
            tk.Label(container, text="Тут ничего нет(" \
                                     "Заказывай и пиши").pack(pady=50)
            return

        for review_id, username, rating, text, order_id, user_id in reviews:

            card = tk.Frame(container, bd=1, relief="solid", padx=10, pady=10, bg="white")
            card.pack(fill="x", padx=10, pady=5)

            tk.Label(card, text=f"{username} • Заказ #{order_id}", font=("Arial", 12, "bold"), bg="white" ).pack(anchor="w")

            tk.Label(card, text="⭐" * int(rating), bg="white" ).pack(anchor="w")

            tk.Label(card, text=text, bg="white", wraplength=600, justify="left" ).pack(anchor="w", pady=(0, 5))

            if getattr(self, "is_admin", False):

                btn_frame = tk.Frame(card, bg="white")
                btn_frame.pack(anchor="e", pady=5)

                tk.Button(btn_frame, text="Удалить", bg="red", fg="white", command=lambda rid=review_id: self.delete_review(rid)).pack(side="right", padx=5)

                tk.Button(btn_frame, text="Пользователь", command=lambda uid=user_id: self.show_user_info(uid) ).pack(side="right", padx=5)

    def delete_review(self, review_id):
        confirm = messagebox.askyesno("Подтверждение", "Удалить отзыв?")

        if not confirm:
            return

        self.cursor.execute("DELETE FROM reviews WHERE id=?", (review_id,))
        self.conn.commit()

        messagebox.showinfo("Готово", "Отзыв удалён")
        self.reviews_screen()

    def show_user_info(self, user_id):
        self.cursor.execute("""
            SELECT username
            FROM users
            WHERE id=?
        """, (user_id,))

        user = self.cursor.fetchone()

        if not user:
            messagebox.showerror("Ошибка", "Пользователь не найден")
            return

        messagebox.showinfo(
            "Пользователь",
            f"Логин: {user[0]}\nID: {user_id}"
        )