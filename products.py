import tkinter as tk
from tkinter import messagebox


class ProductsMixin:

    def main_screen(self):
        self.clear()
        self.header("Товары")

        self.root.after(500, self.check_notifications)

        search_frame = tk.Frame(self.root, bg="#eef1f5")
        search_frame.pack(fill="x", pady=5)

        self.search_entry = tk.Entry(
            search_frame,
            bd=1,
            relief="solid",
            font=("Arial", 11)
        )
        self.search_entry.insert(0, self.search_value)
        self.search_entry.pack(side="left", padx=10)

        tk.Button(search_frame, text="Поиск", command=self.do_search, bg="#1976d2", fg="white", bd=0, padx=10 ).pack(side="left")

        frame = self.create_scrollable()

        query = "SELECT id, name, price FROM products"
        params = []

        if self.search_value:
            query += " WHERE LOWER(name) LIKE ?"
            params.append(f"%{self.search_value.lower()}%")

        self.cursor.execute(query, params)
        products = self.cursor.fetchall()

        if not products:
            tk.Label(frame, text="Нет товаров").pack(pady=50)
            return

        for pid, name, price in products:
            card = tk.Frame(frame, bg="#f5f5f5", padx=15, pady=10 )
            card.pack(fill="x", padx=10, pady=5)

            tk.Label(card, text=name, font=("Arial", 15, "bold"), bg="#f5f5f5" ).pack(anchor="w")

            tk.Label(card, text=f"{price:.2f} ₽", fg="#2e7d32", font=("Arial", 12), bg="#f5f5f5" ).pack(anchor="w", pady=(5, 0))

            tk.Button(card, text="В корзину", command=lambda p=pid: self.add_to_cart(p), bg="#1976d2", fg="white", activebackground="#1565c0", bd=0, padx=10, pady=5 ).pack(anchor="e", pady=5)

    def do_search(self):
        self.search_value = self.search_entry.get()
        self.main_screen()

    def add_to_cart(self, pid):
        self.cursor.execute(
            "INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, 1)",
            (self.user_id, pid)
        )
        self.conn.commit()
        messagebox.showinfo("OK", "Добавлено в корзину")