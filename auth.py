import tkinter as tk
from tkinter import messagebox


class AuthMixin:
    def login_screen(self):
        self.clear()

        frame = tk.Frame(self.root)
        frame.pack(expand=True)

        tk.Label(frame, text="Логин").pack()
        login_entry = tk.Entry(frame)
        login_entry.pack()

        tk.Label(frame, text="Пароль").pack()
        password_entry = tk.Entry(frame, show="*")
        password_entry.pack()

        def login():
            username = login_entry.get()
            password = password_entry.get()

            self.cursor.execute(
                "SELECT id, is_admin, is_courier FROM users WHERE username=? AND password=?",
                (username, password)
            )

            user = self.cursor.fetchone()

            if not user:
                messagebox.showerror("Ошибка", "Неверный логин или пароль")
                return

            self.user_id = user[0]
            self.is_admin = user[1]
            self.is_courier = user[2]

            if self.is_admin == 1:
                self.admin_screen()
            elif self.is_courier == 1:
                self.courier_screen()
            else:
                self.main_screen()

        tk.Button(frame, text="Войти", command=login).pack(pady=10)

        tk.Button(frame, text="Регистрация", command=self.register_screen ).pack()

    def register_screen(self):
        self.clear()

        frame = tk.Frame(self.root)
        frame.pack(expand=True)

        tk.Label(frame, text="Регистрация", font=("Arial", 16, "bold")).pack(pady=10)

        tk.Label(frame, text="Логин").pack()
        login_entry = tk.Entry(frame)
        login_entry.pack()

        tk.Label(frame, text="Пароль").pack()
        password_entry = tk.Entry(frame, show="*")
        password_entry.pack()

        def register():
            username = login_entry.get().strip()
            password = password_entry.get().strip()

            if not username or not password:
                messagebox.showerror("Ошибка", "Заполни все поля")
                return

            self.cursor.execute(
                "SELECT id FROM users WHERE username=?",
                (username,)
            )

            if self.cursor.fetchone():
                messagebox.showerror("Ошибка", "Пользователь уже существует")
                return

            self.cursor.execute("""
                INSERT INTO users (username, password, is_admin, is_courier)
                VALUES (?, ?, 0, 0)
            """, (username, password))

            self.conn.commit()

            messagebox.showinfo("OK", "Регистрация успешна!")
            self.login_screen()

        tk.Button(frame, text="Зарегистрироваться", command=register).pack(pady=10)

        tk.Button(frame, text="Назад", command=self.login_screen ).pack()