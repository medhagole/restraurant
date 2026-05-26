from flask import Flask, render_template, request, redirect, session, flash, url_for
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "super_secret_key"

# DATABASE CONNECTION
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Medha@77$",
        database="restaurant_db"
    )

# =============================
# HOME PAGE
# =============================
@app.route("/")
def home():
    return render_template("home.html")

# =============================
# SIGNUP
# =============================
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        try:
            db = get_db()
            cursor = db.cursor()
            cursor.execute(
                "INSERT INTO users (name,email,password) VALUES (%s,%s,%s)",
                (name, email, password),
            )
            db.commit()
            flash("Account created successfully!", "success")
            return redirect("/login")
        except:
            flash("Email already exists!", "danger")

    return render_template("signup.html")

# =============================
# LOGIN
# =============================
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            flash("Login successful!", "success")
            return redirect("/")
        else:
            flash("Invalid credentials!", "danger")

    return render_template("login.html")

# =============================
# LOGOUT
# =============================
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully!", "info")
    return redirect("/")

# =============================
# MENU
# =============================
@app.route("/menu")
def menu():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    search = request.args.get("search")
    category = request.args.get("category")

    query = "SELECT * FROM menu WHERE 1=1"
    params = []

    if search:
        query += " AND name LIKE %s"
        params.append(f"%{search}%")

    if category:
        query += " AND category=%s"
        params.append(category)

    cursor.execute(query, params)
    items = cursor.fetchall()

    return render_template("menu.html", items=items)

# =============================
# CART
# =============================
@app.route("/add_to_cart/<int:id>")
def add_to_cart(id):
    if "cart" not in session:
        session["cart"] = {}

    cart = session["cart"]
    cart[str(id)] = cart.get(str(id), 0) + 1
    session["cart"] = cart
    flash("Item added to cart!", "success")
    return redirect("/menu")

@app.route("/cart")
def cart():
    cart = session.get("cart", {})
    db = get_db()
    cursor = db.cursor(dictionary=True)

    items = []
    total = 0

    for id, qty in cart.items():
        cursor.execute("SELECT * FROM menu WHERE id=%s", (id,))
        item = cursor.fetchone()
        item["quantity"] = qty
        item["subtotal"] = qty * float(item["price"])
        total += item["subtotal"]
        items.append(item)

    return render_template("cart.html", items=items, total=total)

# =============================
# CHECKOUT
# =============================
@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if "user_id" not in session:
        flash("Please login first!", "warning")
        return redirect("/login")

    if request.method == "POST":
        payment_method = request.form["payment"]

        cart = session.get("cart", {})
        if not cart:
            flash("Cart is empty!", "danger")
            return redirect("/cart")

        db = get_db()
        cursor = db.cursor()

        total = 0
        for id, qty in cart.items():
            cursor.execute("SELECT price FROM menu WHERE id=%s", (id,))
            price = cursor.fetchone()[0]
            total += price * qty

        cursor.execute(
            "INSERT INTO orders (user_id,total_amount,payment_method) VALUES (%s,%s,%s)",
            (session["user_id"], total, payment_method),
        )
        order_id = cursor.lastrowid

        for id, qty in cart.items():
            cursor.execute("SELECT price FROM menu WHERE id=%s", (id,))
            price = cursor.fetchone()[0]
            cursor.execute(
                "INSERT INTO order_items (order_id,menu_id,quantity,price) VALUES (%s,%s,%s,%s)",
                (order_id, id, qty, price),
            )

        db.commit()
        session.pop("cart", None)

        return redirect("/order_success")

    return render_template("checkout.html")

@app.route("/order_success")
def order_success():
    return render_template("order_success.html")

# =============================
# USER ORDERS
# =============================
@app.route("/orders")
def orders():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM orders WHERE user_id=%s", (session["user_id"],))
    orders = cursor.fetchall()

    return render_template("orders.html", orders=orders)

# =============================
# ADMIN DASHBOARD
# =============================
@app.route("/admin")
def admin_dashboard():
    if session.get("role") != "admin":
        return redirect("/")

    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) as total FROM orders")
    total_orders = cursor.fetchone()["total"]

    cursor.execute("SELECT SUM(total_amount) as revenue FROM orders")
    revenue = cursor.fetchone()["revenue"] or 0

    cursor.execute("SELECT COUNT(*) as active FROM orders WHERE status!='Delivered'")
    active = cursor.fetchone()["active"]

    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()

    return render_template(
        "admin_dashboard.html",
        total_orders=total_orders,
        revenue=revenue,
        active=active,
        orders=orders,
    )

# =============================
# KOT VIEW
# =============================
@app.route("/kot")
def kot():
    if session.get("role") != "admin":
        return redirect("/")

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM orders WHERE status!='Delivered'")
    orders = cursor.fetchall()

    return render_template("kot.html", orders=orders)


# =============================
# UPDATE CART QUANTITY
# =============================
@app.route("/update_cart/<int:id>/<action>")
def update_cart(id, action):
    cart = session.get("cart", {})

    if str(id) in cart:
        if action == "increase":
            cart[str(id)] += 1
        elif action == "decrease":
            cart[str(id)] -= 1
            if cart[str(id)] <= 0:
                cart.pop(str(id))
        elif action == "remove":
            cart.pop(str(id))

    session["cart"] = cart
    return redirect("/cart")

    # =============================
# ADMIN MENU MANAGEMENT
# =============================

@app.route("/admin/menu")
def admin_menu():
    if session.get("role") != "admin":
        return redirect("/")

    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM menu")
    items = cursor.fetchall()
    return render_template("admin_menu.html", items=items)


@app.route("/admin/add_menu", methods=["POST"])
def add_menu():
    if session.get("role") != "admin":
        return redirect("/")

    name = request.form["name"]
    description = request.form["description"]
    price = request.form["price"]
    category = request.form["category"]
    image = request.form["image"]

    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        INSERT INTO menu (name,description,price,category,image)
        VALUES (%s,%s,%s,%s,%s)
    """, (name,description,price,category,image))
    db.commit()

    flash("Menu item added!", "success")
    return redirect("/admin/menu")


@app.route("/admin/delete_menu/<int:id>")
def delete_menu(id):
    if session.get("role") != "admin":
        return redirect("/")

    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM menu WHERE id=%s", (id,))
    db.commit()

    flash("Item deleted!", "danger")
    return redirect("/admin/menu")


@app.route("/admin/update_status/<int:id>/<status>")
def update_status(id, status):
    if session.get("role") != "admin":
        return redirect("/")

    db = get_db()
    cursor = db.cursor()
    cursor.execute("UPDATE orders SET status=%s WHERE id=%s", (status,id))
    db.commit()

    return redirect(request.referrer)


