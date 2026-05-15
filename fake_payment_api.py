import time
import random


class FakeStripeAPI:

    @staticmethod
    def create_token(card_number, exp, cvv):
        time.sleep(1)

        if not card_number.isdigit() or len(card_number) < 12:
            return {"success": False, "error": "Invalid card number"}

        if not cvv.isdigit() or len(cvv) != 3:
            return {"success": False, "error": "Invalid CVV"}

        token = "tok_" + str(random.randint(100000, 999999))
        return {"success": True, "token": token}

    @staticmethod
    def charge(token, amount):
        time.sleep(2)

        if random.random() < 0.9:
            return {
                "success": True,
                "payment_id": "pay_" + str(random.randint(100000, 999999)),
                "status": "succeeded"
            }
        else:
            return {
                "success": False,
                "error": "Payment declined"
            }