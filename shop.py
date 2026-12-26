import json
from pathlib import Path
from datetime import datetime
from flask import request, flash

DATA = Path(__file__).parent

def read_json(filename, default):
    try:
        with (DATA / filename).open("r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return default

def write_json(filename, data):
    with (DATA / filename).open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

class Product:
    def __init__(self, id, name, price, quantity):
        self.id = id
        self.name = name
        self.price = price
        self.quantity = quantity

class Shop:
    def get_products(self):
        return read_json("products.json", [])

    def show_products(self):
        return self.get_products()

    def get_form_quantity(self):
        try:
            quantity = int(request.form.get("quantity", ""))
            return quantity
        except (ValueError, TypeError):
            return 0

    def add_to_cart(self, cart, product_id, quantity):
        if quantity <= 0:
            flash("تعداد باید عدد صحیح و بزرگ‌تر از صفر باشد.", "error")
            return False
        product = next((p for p in self.get_products()
                        if p.get("id") == product_id), None)
        if not product:
            flash("محصول موردنظر پیدا نشد.", "error")
            return False
        current = int(cart.get(str(product_id), 0))
        if current + quantity > product.get("quantity", 0):
            flash("موجودی کافی نیست.", "error")
            return False
        cart[str(product_id)] = current + quantity
        return True

    def cart_details(self, cart):
        products = self.get_products()
        items, total = [], 0
        for product_id, quantity in cart.items():
            product = next((p for p in products
                            if p.get("id") == int(product_id)), None)
            if product:
                line_total = product["price"] * quantity
                items.append({"id": product["id"], "name": product["name"],
                              "price": product["price"], "quantity": quantity,
                              "line_total": line_total})
                total += line_total
        return items, total

    def show_cart(self, cart):
        return self.cart_details(cart)

    def remove_from_cart(self, cart, product_id):
        key = str(product_id)
        if key not in cart:
            return False
        del cart[key]
        return True

    def checkout(self, username, cart):
        if not cart:
            flash("سبد خرید خالی است.", "error")
            return False
        products = self.get_products()
        items, total = self.cart_details(cart)
        if not items:
            flash("محصولی برای خرید وجود ندارد.", "error")
            return False

        # موجودی دوباره در لحظه نهایی‌سازی بررسی می‌شود.
        for item in items:
            product = next((p for p in products if p["id"] == item["id"]), None)
            if not product or product["quantity"] < item["quantity"]:
                flash(f"موجودی {item['name']} کافی نیست. سبد خرید را اصلاح کنید.", "error")
                return False

        for item in items:
            product = next(p for p in products if p["id"] == item["id"])
            product["quantity"] -= item["quantity"]

        orders = read_json("orders.json", [])
        orders.append({
            "username": username,
            "products": [
                {"product_id": item["id"], "name": item["name"],
                 "quantity": item["quantity"], "price": item["price"]}
                for item in items
            ],
            "total": total,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        write_json("products.json", products)
        write_json("orders.json", orders)
        return True

    def purchase_history(self, username):
        return [order for order in read_json("orders.json", [])
                if order.get("username") == username]
