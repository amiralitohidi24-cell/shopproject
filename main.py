from flask import Flask, render_template, redirect, url_for, session, flash
from admin import Admin
from user import User
from shop import Shop

app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deployment"

admin_manager = Admin()
user_manager = User()
shop_manager = Shop()

@app.context_processor
def inject_user():
    return {
        "logged_in_user": session.get("username"),
        "is_admin": session.get("is_admin", False)
    }

@app.route("/")
def home():
    products = shop_manager.get_products()
    return render_template("index.html", products=products)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if user_manager.signup_request():
        return redirect(url_for("login"))
    return render_template("auth.html", mode="signup")

@app.route("/login", methods=["GET", "POST"])
def login():
    username = user_manager.login_request()
    if username:
        session.clear()
        session["username"] = username
        session["cart"] = {}
        flash("با موفقیت وارد شدید.", "success")
        return redirect(url_for("home"))
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    flash("از حساب خارج شدید.", "info")
    return redirect(url_for("home"))

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if admin_manager.login_request():
        session.clear()
        session["is_admin"] = True
        flash("ورود مدیر موفق بود.", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("auth.html", mode="admin")

@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    flash("از پنل مدیریت خارج شدید.", "info")
    return redirect(url_for("home"))

@app.route("/admin")
def admin_dashboard():
    if not session.get("is_admin"):
        flash("ابتدا به‌عنوان مدیر وارد شوید.", "error")
        return redirect(url_for("admin_login"))
    return render_template(
        "admin.html",
        products=admin_manager.get_products(),
        users=admin_manager.get_users(),
        orders=admin_manager.get_purchases()
    )

@app.route("/admin/product/add", methods=["POST"])
def add_product():
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    if admin_manager.add_product_request():
        flash("محصول اضافه شد.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/product/<int:product_id>/update", methods=["POST"])
def update_product(product_id):
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    if admin_manager.update_product_request(product_id):
        flash("محصول ویرایش شد.", "success")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/product/<int:product_id>/delete", methods=["POST"])
def delete_product(product_id):
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))
    if admin_manager.delete_product(product_id):
        flash("محصول حذف شد.", "success")
    else:
        flash("محصول پیدا نشد.", "error")
    return redirect(url_for("admin_dashboard"))

@app.route("/cart")
def cart():
    if not session.get("username"):
        flash("برای مشاهده سبد خرید وارد حساب شوید.", "error")
        return redirect(url_for("login"))
    items, total = shop_manager.cart_details(session.get("cart", {}))
    return render_template("cart.html", items=items, total=total)

@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    if not session.get("username"):
        flash("ابتدا وارد حساب شوید.", "error")
        return redirect(url_for("login"))
    cart_data = session.get("cart", {})
    quantity = shop_manager.get_form_quantity()
    if shop_manager.add_to_cart(cart_data, product_id, quantity):
        session["cart"] = cart_data
        flash("محصول به سبد خرید اضافه شد.", "success")
    return redirect(url_for("home"))

@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart_data = session.get("cart", {})
    if shop_manager.remove_from_cart(cart_data, product_id):
        session["cart"] = cart_data
        flash("محصول از سبد حذف شد.", "success")
    else:
        flash("این محصول در سبد خرید نیست.", "error")
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["POST"])
def checkout():
    if not session.get("username"):
        return redirect(url_for("login"))
    if shop_manager.checkout(session["username"], session.get("cart", {})):
        session["cart"] = {}
        flash("خرید با موفقیت ثبت شد.", "success")
    return redirect(url_for("cart"))

@app.route("/history")
def history():
    if not session.get("username"):
        return redirect(url_for("login"))
    orders = shop_manager.purchase_history(session["username"])
    return render_template("history.html", orders=orders)

if __name__ == "__main__":
    app.run(debug=True)
