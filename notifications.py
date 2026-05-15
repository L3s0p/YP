import tkinter as tk
from tkinter import messagebox


class NotificationsMixin:

    def check_notifications(self):
        if not self.user_id:
            return
        
        self.cursor.execute("""
            SELECT id, text, order_id
            FROM notifications
            WHERE user_id=? AND is_read=0
        """, (self.user_id,))

        notes = self.cursor.fetchall()

        for nid, text, order_id in notes:

            result = messagebox.askyesno(
                "Уведомление",
                f"{text}\n\nХотите оставить отзыв?"
            )

            if result and order_id:
                self.review_after_order(order_id)

            self.cursor.execute(
                "UPDATE notifications SET is_read=1 WHERE id=?",
                (nid,)
            )

        self.conn.commit()

    def create_notification(self, user_id, text, order_id=None):
        self.cursor.execute("""
            INSERT INTO notifications (user_id, text, order_id)
            VALUES (?, ?, ?)
        """, (user_id, text, order_id))

        self.conn.commit()