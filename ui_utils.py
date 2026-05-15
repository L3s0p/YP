import tkinter as tk


class UIMixin:
    def create_scrollable(self):
        container = tk.Frame(self.root)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container, bg="#eef1f5")
        scrollbar = tk.Scrollbar(container, command=canvas.yview)

        scroll_frame = tk.Frame(canvas, bg="#eef1f5")

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", on_mousewheel)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        return scroll_frame

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def header(self, title):
        top = tk.Frame(self.root, bg="#222")
        top.pack(fill="x")

        tk.Label(top, text=title, fg="white", bg="#222", font=("Arial", 20, "bold") ).pack(side="left", padx=15, pady=10)

        btn_frame = tk.Frame(top, bg="#222")
        btn_frame.pack(side="right", padx=10)

        def nav_button(text, cmd):
            return tk.Button(btn_frame, text=text, command=cmd, bg="#444", fg="white", activebackground="#666", activeforeground="white", bd=0, padx=10, pady=5 )

        nav_button("Товары", self.main_screen).pack(side="left", padx=5)
        nav_button("Корзина", self.cart_screen).pack(side="left", padx=5)
        nav_button("Заказы", self.orders_screen).pack(side="left", padx=5)
        nav_button("Отзывы", self.reviews_screen).pack(side="left", padx=5)

        if hasattr(self, "is_admin") and self.is_admin == 1:
            nav_button("Админка", self.admin_screen).pack(side="left", padx=5)

        if hasattr(self, "is_courier") and self.is_courier == 1:
            nav_button("Курьер", self.courier_screen).pack(side="left", padx=5)

    def translate_status(self, status):
        return {"paid": "Оплачен", "returned": "Возвращён"}.get(status, status)