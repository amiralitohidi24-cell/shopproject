import json
from pathlib import Path
from flask import request, flash
from werkzeug.security import check_password_hash

DATA = Path(__file__).parent

def read_json(filename, default):
    path = DATA / filename
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return default

def write_json(filename, data):
    with (DATA / filename).open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

class Admin:
    def login(self, username, password):
        admin = read_json("admin.json", {})
        saved = admin.get("password", "")
        if username != admin.get("username"):
            return False
        if saved.startswith("pbkdf2:") or saved.startswith("scrypt:"):
            return check_password_hash(saved, password)
        return password == saved

    def login_request(self):
        if request.method != "POST":
            return False
        if self.login(request.form.get("username", "").strip(),
                      request.form.get("password", "")):
            return True
        flash("نام کاربری یا رمز مدیر اشتباه است.", "error")
        return False

    def get_products(self):
        return read_json("products.json", [])

    def show_products(self):
        return self.get_products()

    def add_product(self, name, price, quantity):
        name = name.strip()
        if not name or price <= 0 or quantity < 0:
            return False
        products = self.get_products()
        new_id = max([p.get("id", 0) for p in products], default=0) + 1
        products.append({"id": new_id, "name": name,
                         "price": price, "quantity": quantity})
        write_json("products.json", products)
        return True

    def add_product_request(self):
        try:
            name = request.form.get("name", "")
            price = int(request.form.get("price", ""))
            quantity = int(request.form.get("quantity", ""))
            if self.add_product(name, price, quantity):
                return True
            flash("نام محصول معتبر، قیمت مثبت و موجودی غیرمنفی وارد کنید.", "error")
        except (ValueError, TypeError):
            flash("قیمت و موجودی باید عدد صحیح باشند.", "error")
        return False

    def delete_product(self, product_id):
        products = self.get_products()
        updated = [p for p in products if p.get("id") != product_id]
        if len(updated) == len(products):
            return False
        write_json("products.json", updated)
        return True

    def update_product(self, product_id, field, value):
        products = self.get_products()
        product = next((p for p in products if p.get("id") == product_id), None)
        if not product:
            return False
        if field == "name":
            if not str(value).strip():
                return False
            product["name"] = str(value).strip()
        elif field == "price":
            if int(value) <= 0:
                return False
            product["price"] = int(value)
        elif field == "quantity":
            if int(value) < 0:
                return False
            product["quantity"] = int(value)
        else:
            return False
        write_json("products.json", products)
        return True

    def update_product_request(self, product_id):
        try:
            field = request.form.get("field")
            value = request.form.get("value", "")
            if self.update_product(product_id, field, value):
                return True
            flash("اطلاعات واردشده معتبر نیست.", "error")
        except (ValueError, TypeError):
            flash("مقدار واردشده معتبر نیست.", "error")
        return False

    def get_users(self):
        return read_json("users.json", [])

    def show_users(self):
        return self.get_users()

    def get_purchases(self):
        return read_json("orders.json", [])

    def show_purchases(self):
        return self.get_purchases()
