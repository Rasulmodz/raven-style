import os
import re
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from uuid import uuid4

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-publishing")
DB = os.path.join(os.path.dirname(__file__), "raven.db")

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

TEXT = {
    "ky": {
        "orders":"ЗАКАЗДАР","admin":"АДМИН",
        "collection":"КОЛЛЕКЦИЯ","brand":"БРЕНД","cart":"СЕБЕТ","account":"АККАУНТ",
        "login":"КИРҮҮ","register":"КАТТАЛУУ","logout":"ЧЫГУУ",
        "new":"ЖАҢЫ СЕЗОН · ЖАҢЫ МҮНӨЗ","hero1":"ӨЗ СТИЛИҢДИ","hero2":"ТАНДА.",
        "hero_copy":"Өзүңдүн стилиңди танда. Өзүңдүн эрежелериң менен жаша.",
        "view":"КОЛЛЕКЦИЯНЫ КӨРҮҮ","curated":"СИЗ ҮЧҮН ТАНДАЛГАН","heading":"КОЛЛЕКЦИЯ",
        "sub":"Жаңы коллекция жакында чыгат.","empty":"Азырынча товар жок. Жаңы коллекцияны күтүңүз.",
        "about":"КИЙИМДЕН ДА КӨБҮРӨӨК","statement":"СТИЛЬ — СЕНИН","statement2":"МҮНӨЗҮҢ.",
        "about_copy":"RAVEN STYLE — бул сенин мүнөзүң, тандооң жана өзгөчөлүгүң.",
        "footer":"Бардык укуктар корголгон.","empty_cart":"Себетиңиз азырынча бош.",
        "shop":"ДҮКӨНГӨ ӨТҮҮ","your_selection":"СИЗ ТАНДАГАН","checkout":"ЗАКАЗ БЕРҮҮ",
        "update":"СЕБЕТТИ ЖАҢЫРТУУ","total":"ЖАЛПЫ СУММА","order":"ЗАКАЗ",
        "name":"Атыңыз","phone":"Телефон номериңиз","address":"Жеткирүү дареги",
        "confirm":"ЗАКАЗДЫ ТАСТЫКТОО","payment_note":"Бул версияда онлайн төлөм кошулган эмес.",
        "thanks":"РАХМАТ","received":"Заказыңыз кабыл алынды. Дүкөндүн администратору сиз менен байланышат.",
        "back":"БАШКЫ БЕТКЕ","admin":"АДМИН","password":"Сырсөз","no_orders":"Азырынча заказ жок.",
        "wrong":"Сырсөз туура эмес.","fill":"Бардык талааларды толтуруңуз.",
        "added":"Товар себетке кошулду.","add_to_cart":"СЕБЕТКЕ КОШУУ","out_of_stock":"Товар түгөндү.","buy_now":"АЗЫР САТЫП АЛУУ","email":"Email дареги","username":"Колдонуучу аты",
        "password2":"Сырсөздү кайталаңыз","create_account":"АККАУНТ ТҮЗҮҮ",
        "have_account":"Аккаунтуңуз барбы?","no_account":"Аккаунтуңуз жокпу?",
        "welcome":"Кош келиңиз","registered":"Каттоо ийгиликтүү аяктады. Эми аккаунтуңузга кирсеңиз болот.",
        "login_error":"Email же сырсөз туура эмес.","email_exists":"Бул email мурун катталган.",
        "password_mismatch":"Сырсөздөр дал келген жок.","password_short":"Сырсөз кеминде 8 белгиден турушу керек.",
        "username_short":"Колдонуучу аты кеминде 2 белгиден турушу керек.",
        "profile":"ЖЕКЕ КАБИНЕТ","logged_as":"Сиз аккаунтка кирдиңиз:",
         "login_title":"АККАУНТКА КИРҮҮ","register_title":"КАТТАЛУУ",
        "products":"ТОВАРЛАР","categories":"КАТЕГОРИЯЛАР","add_product":"ТОВАР КОШУУ",
        "product_name":"Товардын аталышы","description":"Сүрөттөмө","price":"Баасы (сом)",
        "category":"Категория","sizes":"Өлчөмдөр (мисалы: S, M, L, XL)","stock":"Саны",
        "image":"Товардын сүрөтү","save_product":"ТОВАРДЫ САКТОО","delete":"ӨЧҮРҮҮ",
        "add_category":"КАТЕГОРИЯ КОШУУ","category_name":"Категориянын аты","no_products":"Азырынча товар жок.",
        "manage_products":"ТОВАРЛАРДЫ БАШКАРУУ","manage_categories":"КАТЕГОРИЯЛАРДЫ БАШКАРУУ",
        "image_error":"JPG, PNG же WEBP сүрөт тандаңыз (5 MB чейин).",
        "product_added":"Товар ийгиликтүү кошулду.","category_added":"Категория кошулду."
    },
    "ru": {
        "orders":"ЗАКАЗЫ","admin":"АДМИН",
        "collection":"КОЛЛЕКЦИЯ","brand":"БРЕНД","cart":"КОРЗИНА","account":"АККАУНТ",
        "login":"ВОЙТИ","register":"РЕГИСТРАЦИЯ","logout":"ВЫЙТИ",
        "new":"НОВЫЙ СЕЗОН · НОВЫЙ ХАРАКТЕР","hero1":"СОЗДАЙ СВОЙ","hero2":"СТИЛЬ.",
        "hero_copy":"Выбирай свой стиль. Живи по своим правилам.","view":"СМОТРЕТЬ КОЛЛЕКЦИЮ",
        "curated":"ВЫБРАНО ДЛЯ ВАС","heading":"КОЛЛЕКЦИЯ","sub":"Новая коллекция скоро появится.",
        "empty":"Пока товаров нет. Следите за запуском новой коллекции.",
        "about":"БОЛЬШЕ, ЧЕМ ОДЕЖДА","statement":"СТИЛЬ — ЭТО ТВОЁ","statement2":"ЗАЯВЛЕНИЕ.",
        "about_copy":"RAVEN STYLE — это твой характер, выбор и индивидуальность.",
        "footer":"Все права защищены.","empty_cart":"Ваша корзина пока пуста.",
        "shop":"В МАГАЗИН","your_selection":"ВАШ ВЫБОР","checkout":"ОФОРМИТЬ ЗАКАЗ",
        "update":"ОБНОВИТЬ КОРЗИНУ","total":"ИТОГО","order":"ЗАКАЗ",
        "name":"Ваше имя","phone":"Номер телефона","address":"Адрес доставки",
        "confirm":"ПОДТВЕРДИТЬ ЗАКАЗ","payment_note":"В этой версии онлайн-оплата пока не подключена.",
        "thanks":"СПАСИБО","received":"Ваш заказ принят. Администратор магазина свяжется с вами.",
        "back":"НА ГЛАВНУЮ","admin":"АДМИН","password":"Пароль","no_orders":"Пока заказов нет.",
        "wrong":"Неверный пароль.","fill":"Заполните все поля.","added":"Товар добавлен в корзину.","add_to_cart":"В КОРЗИНУ","out_of_stock":"Товар закончился.","buy_now":"КУПИТЬ СЕЙЧАС",
        "email":"Электронная почта","username":"Имя пользователя","password2":"Повторите пароль",
        "create_account":"СОЗДАТЬ АККАУНТ","have_account":"Уже есть аккаунт?","no_account":"Нет аккаунта?",
        "welcome":"Добро пожаловать","registered":"Регистрация прошла успешно. Теперь войдите в аккаунт.",
        "login_error":"Неверная почта или пароль.","email_exists":"Этот email уже зарегистрирован.",
        "password_mismatch":"Пароли не совпадают.","password_short":"Пароль должен содержать минимум 8 символов.",
        "username_short":"Имя пользователя должно содержать минимум 2 символа.",
        "profile":"ЛИЧНЫЙ КАБИНЕТ","logged_as":"Вы вошли как:",
         "login_title":"ВХОД В АККАУНТ","register_title":"РЕГИСТРАЦИЯ",
        "products":"ТОВАРЫ","categories":"КАТЕГОРИИ","add_product":"ДОБАВИТЬ ТОВАР",
        "product_name":"Название товара","description":"Описание","price":"Цена (сом)",
        "category":"Категория","sizes":"Размеры (например: S, M, L, XL)","stock":"Количество",
        "image":"Фото товара","save_product":"СОХРАНИТЬ ТОВАР","delete":"УДАЛИТЬ",
        "add_category":"ДОБАВИТЬ КАТЕГОРИЮ","category_name":"Название категории","no_products":"Пока товаров нет.",
        "manage_products":"УПРАВЛЕНИЕ ТОВАРАМИ","manage_categories":"УПРАВЛЕНИЕ КАТЕГОРИЯМИ",
        "image_error":"Выберите JPG, PNG или WEBP (до 5 МБ).",
        "product_added":"Товар успешно добавлен.","category_added":"Категория добавлена."
    },
    "en": {
        "orders":"ORDERS","admin":"ADMIN",
        "collection":"COLLECTION","brand":"BRAND","cart":"BAG","account":"ACCOUNT",
        "login":"LOG IN","register":"SIGN UP","logout":"LOG OUT",
        "new":"NEW SEASON · NEW ATTITUDE","hero1":"OWN YOUR","hero2":"STYLE.",
        "hero_copy":"Choose your style. Live by your own rules.","view":"EXPLORE COLLECTION",
        "curated":"CURATED FOR YOU","heading":"THE COLLECTION","sub":"A new collection is coming soon.",
        "empty":"No products yet. Stay tuned for the new collection.",
        "about":"MORE THAN CLOTHING","statement":"STYLE IS YOUR","statement2":"STATEMENT.",
        "about_copy":"RAVEN STYLE is your character, your choice, your identity.",
        "footer":"All rights reserved.","empty_cart":"Your bag is currently empty.",
        "shop":"GO TO SHOP","your_selection":"YOUR SELECTION","checkout":"CHECK OUT",
        "update":"UPDATE BAG","total":"TOTAL","order":"ORDER",
        "name":"Your name","phone":"Phone number","address":"Delivery address",
        "confirm":"PLACE ORDER","payment_note":"Online payment is not available in this version yet.",
        "thanks":"THANK YOU","received":"Your order has been received. Our store admin will contact you.",
        "back":"BACK TO HOME","admin":"ADMIN","password":"Password","no_orders":"No orders yet.",
        "wrong":"Incorrect password.","fill":"Please complete all fields.","added":"Product added to bag.","add_to_cart":"ADD TO BAG","out_of_stock":"This item is out of stock.","buy_now":"BUY NOW",
        "email":"Email address","username":"Username","password2":"Confirm password",
        "create_account":"CREATE ACCOUNT","have_account":"Already have an account?","no_account":"Don't have an account?",
        "welcome":"Welcome","registered":"Registration successful. You can now log in.",
        "login_error":"Incorrect email or password.","email_exists":"This email is already registered.",
        "password_mismatch":"Passwords do not match.","password_short":"Password must be at least 8 characters.",
        "username_short":"Username must be at least 2 characters.",
        "profile":"MY ACCOUNT","logged_as":"You are signed in as:",
        "login_title":"ACCOUNT LOGIN","register_title":"CREATE ACCOUNT",
        "products":"PRODUCTS","categories":"CATEGORIES","add_product":"ADD PRODUCT",
        "product_name":"Product name","description":"Description","price":"Price (KGS)",
        "category":"Category","sizes":"Sizes (e.g. S, M, L, XL)","stock":"Stock quantity",
        "image":"Product image","save_product":"SAVE PRODUCT","delete":"DELETE",
        "add_category":"ADD CATEGORY","category_name":"Category name","no_products":"No products yet.",
        "manage_products":"PRODUCT MANAGEMENT","manage_categories":"CATEGORY MANAGEMENT",
        "image_error":"Please select a JPG, PNG or WEBP image (max 5 MB).",
        "product_added":"Product added successfully.","category_added":"Category added successfully."
    }
}

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT NOT NULL,
            phone TEXT NOT NULL, address TEXT NOT NULL, items TEXT NOT NULL,
            total INTEGER NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            description TEXT DEFAULT '', price INTEGER NOT NULL,
            category_id INTEGER, sizes TEXT DEFAULT '', stock INTEGER DEFAULT 0,
            image TEXT DEFAULT '', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(category_id) REFERENCES categories(id)
        )""")
        for category in ("MEN", "WOMEN", "SHOES", "ACCESSORIES"):
            conn.execute("INSERT OR IGNORE INTO categories(name) VALUES (?)", (category,))

def allowed_image(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def get_products():
    with db() as conn:
        rows = conn.execute("""SELECT p.*, c.name AS category_name
            FROM products p LEFT JOIN categories c ON c.id=p.category_id
            ORDER BY p.id DESC""").fetchall()
        return [dict(row) for row in rows]

@app.before_request
def set_language():
    lang = request.args.get("lang")
    if lang in TEXT:
        session["lang"] = lang
    if session.get("lang") not in TEXT:
        session["lang"] = "ky"

@app.context_processor
def inject_globals():
    lang = session.get("lang", "ky")
    return {"cart_count": sum(int(v) for v in session.get("cart", {}).values()),
            "lang": lang, "t": TEXT[lang], "current_user": session.get("username")}

def cart_items():
    cart = session.get("cart", {})
    result, total = [], 0
    for product in get_products():
        qty = int(cart.get(str(product["id"]), 0))
        if qty > 0:
            item = dict(product)
            item["qty"] = qty
            item["subtotal"] = qty * product["price"]
            result.append(item)
            total += item["subtotal"]
    return result, total

@app.route("/")
def home():
    with db() as conn:
        categories = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    selected_category = request.args.get("category", type=int)
    products = get_products()
    if selected_category:
        products = [p for p in products if p["category_id"] == selected_category]
    return render_template("index.html", products=products, categories=categories,
                           selected_category=selected_category)

@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("account"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")
        tr = TEXT[session.get("lang", "ky")]
        if len(username) < 2:
            flash(tr["username_short"])
        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            flash("Email туура эмес." if session.get("lang") == "ky" else "Некорректный email." if session.get("lang") == "ru" else "Please enter a valid email.")
        elif len(password) < 8:
            flash(tr["password_short"])
        elif password != password2:
            flash(tr["password_mismatch"])
        else:
            try:
                with db() as conn:
                    cur = conn.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                                       (username, email, generate_password_hash(password)))
                    user_id = cur.lastrowid
                session["user_id"] = user_id
                session["username"] = username
                flash(tr["welcome"])
                return redirect(url_for("account"))
            except sqlite3.IntegrityError:
                flash(tr["email_exists"])
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("account"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db() as conn:
            user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("account"))
        flash(TEXT[session.get("lang", "ky")]["login_error"])
    return render_template("login.html")

@app.route("/account")
def account():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    return render_template("account.html")

@app.post("/logout")
def logout():
    session.pop("user_id", None)
    session.pop("username", None)
    return redirect(url_for("home"))

@app.post("/add/<int:product_id>")
def add_to_cart(product_id):
    if not any(p["id"] == product_id for p in get_products()):
        return redirect(url_for("home"))
    cart = session.get("cart", {})
    key = str(product_id)
    product = next(p for p in get_products() if p["id"] == product_id)
    if product["stock"] < 1:
        flash(TEXT[session.get("lang", "ky")]["out_of_stock"])
        return redirect(request.referrer or url_for("home"))
    cart[key] = min(int(cart.get(key, 0)) + 1, product["stock"], 20)
    session["cart"] = cart
    flash(TEXT[session.get("lang", "ky")]["added"])
    return redirect(request.referrer or url_for("home"))

@app.post("/buy/<int:product_id>")
def buy_now(product_id):
    product = next((p for p in get_products() if p["id"] == product_id), None)
    if not product or product["stock"] < 1:
        flash(TEXT[session.get("lang", "ky")]["empty"])
        return redirect(url_for("home"))
    session["direct_checkout"] = {"product_id": product_id, "qty": 1}
    return redirect(url_for("checkout"))

@app.route("/cart")
def cart():
    items, total = cart_items()
    return render_template("cart.html", items=items, total=total)

@app.post("/update-cart")
def update_cart():
    cart = session.get("cart", {})
    for key in list(cart):
        try:
            qty = int(request.form.get(key, 0))
        except ValueError:
            qty = 0
        if qty <= 0:
            cart.pop(key, None)
        else:
            product = next((p for p in get_products() if str(p["id"]) == key), None)
            if not product or product["stock"] < 1:
                cart.pop(key, None)
            else:
                cart[key] = min(qty, 20, product["stock"])
    session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    direct = session.get("direct_checkout")
    if direct:
        product = next((p for p in get_products() if p["id"] == int(direct.get("product_id", 0))), None)
        if not product or product["stock"] < int(direct.get("qty", 1)):
            session.pop("direct_checkout", None)
            return redirect(url_for("home"))
        item = dict(product)
        item["qty"] = int(direct.get("qty", 1))
        item["subtotal"] = item["qty"] * item["price"]
        items, total = [item], item["subtotal"]
    else:
        items, total = cart_items()
    if not items:
        return redirect(url_for("cart"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        if not all([name, phone, address]):
            flash(TEXT[session.get("lang", "ky")]["fill"])
            return render_template("checkout.html", items=items, total=total)
        summary = "; ".join(f'{i["name"]} x{i["qty"]}' for i in items)
        try:
            with db() as conn:
                conn.execute("BEGIN IMMEDIATE")
                for item in items:
                    changed = conn.execute(
                        "UPDATE products SET stock=stock-? WHERE id=? AND stock>=?",
                        (item["qty"], item["id"], item["qty"])
                    ).rowcount
                    if changed != 1:
                        raise ValueError("stock")
                conn.execute(
                    "INSERT INTO orders (customer, phone, address, items, total) VALUES (?, ?, ?, ?, ?)",
                    (name, phone, address, summary, total)
                )
        except ValueError:
            flash(TEXT[session.get("lang", "ky")]["out_of_stock"])
            if direct:
                session.pop("direct_checkout", None)
            else:
                session["cart"] = {}
            return redirect(url_for("home"))
        if direct:
            session.pop("direct_checkout", None)
        else:
            session["cart"] = {}
        return render_template("success.html", name=name)
    return render_template("checkout.html", items=items, total=total)

@app.route("/admin", methods=["GET", "POST"])
def admin():
    password = os.environ.get("ADMIN_PASSWORD")
    if not password:
        return "Set ADMIN_PASSWORD before starting the store.", 503
    if request.method == "POST":
        if request.form.get("password") == password:
            session["admin"] = True
            return redirect(url_for("admin"))
        flash(TEXT[session.get("lang", "ky")]["wrong"])
    if not session.get("admin"):
        return render_template("admin_login.html")
    with db() as conn:
        orders = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 100").fetchall()
        categories = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    return render_template("admin.html", orders=orders, categories=categories, products=get_products())

@app.post("/admin/products/add")
def admin_add_product():
    if not session.get("admin"):
        return redirect(url_for("admin"))
    tr = TEXT[session.get("lang", "ky")]
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    category_id = request.form.get("category_id", "").strip()
    sizes = request.form.get("sizes", "").strip()
    try:
        price = int(request.form.get("price", "0"))
        stock = int(request.form.get("stock", "0"))
    except ValueError:
        price, stock = 0, -1
    photo = request.files.get("image")
    if not name or price <= 0 or stock < 0 or not category_id:
        flash(tr["fill"])
        return redirect(url_for("admin"))
    if not photo or not photo.filename or not allowed_image(photo.filename):
        flash(tr["image_error"])
        return redirect(url_for("admin"))
    ext = secure_filename(photo.filename).rsplit(".", 1)[1].lower()
    filename = f"{uuid4().hex}.{ext}"
    photo.save(os.path.join(UPLOAD_FOLDER, filename))
    with db() as conn:
        exists = conn.execute("SELECT id FROM categories WHERE id=?", (int(category_id),)).fetchone()
        if not exists:
            os.remove(os.path.join(UPLOAD_FOLDER, filename))
            flash(tr["fill"])
            return redirect(url_for("admin"))
        conn.execute("""INSERT INTO products(name,description,price,category_id,sizes,stock,image)
            VALUES(?,?,?,?,?,?,?)""", (name, description, price, int(category_id), sizes, stock, filename))
    flash(tr["product_added"])
    return redirect(url_for("admin"))

@app.route("/admin/products/<int:product_id>/edit", methods=["GET", "POST"])
def admin_edit_product(product_id):
    if not session.get("admin"):
        return redirect(url_for("admin"))
    with db() as conn:
        product = conn.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
        categories = conn.execute("SELECT * FROM categories ORDER BY name").fetchall()
    if not product:
        return redirect(url_for("admin"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        category_id = request.form.get("category_id", "").strip()
        sizes = request.form.get("sizes", "").strip()
        try:
            price = int(request.form.get("price", "0"))
            stock = int(request.form.get("stock", "0"))
            category_id = int(category_id)
        except (ValueError, TypeError):
            flash(TEXT[session.get("lang", "ky")]["fill"])
            return redirect(url_for("admin_edit_product", product_id=product_id))
        if not name or price <= 0 or stock < 0:
            flash(TEXT[session.get("lang", "ky")]["fill"])
            return redirect(url_for("admin_edit_product", product_id=product_id))
        photo = request.files.get("image")
        image_name = product["image"]
        if photo and photo.filename:
            if not allowed_image(photo.filename):
                flash(TEXT[session.get("lang", "ky")]["image_error"])
                return redirect(url_for("admin_edit_product", product_id=product_id))
            ext = secure_filename(photo.filename).rsplit(".", 1)[1].lower()
            image_name = f"{uuid4().hex}.{ext}"
            photo.save(os.path.join(UPLOAD_FOLDER, image_name))
        with db() as conn:
            conn.execute("""UPDATE products SET name=?, description=?, price=?, category_id=?,
                sizes=?, stock=?, image=? WHERE id=?""",
                (name, description, price, category_id, sizes, stock, image_name, product_id))
        if image_name != product["image"] and product["image"]:
            try:
                os.remove(os.path.join(UPLOAD_FOLDER, product["image"]))
            except OSError:
                pass
        return redirect(url_for("admin"))
    return render_template("admin_edit_product.html", product=product, categories=categories)

@app.post("/admin/products/<int:product_id>/delete")
def admin_delete_product(product_id):
    if not session.get("admin"):
        return redirect(url_for("admin"))
    with db() as conn:
        row = conn.execute("SELECT image FROM products WHERE id=?", (product_id,)).fetchone()
        conn.execute("DELETE FROM products WHERE id=?", (product_id,))
    if row and row["image"]:
        try:
            os.remove(os.path.join(UPLOAD_FOLDER, row["image"]))
        except OSError:
            pass
    return redirect(url_for("admin"))

@app.post("/admin/categories/add")
def admin_add_category():
    if not session.get("admin"):
        return redirect(url_for("admin"))
    name = request.form.get("name", "").strip()
    if name:
        try:
            with db() as conn:
                conn.execute("INSERT INTO categories(name) VALUES (?)", (name,))
            flash(TEXT[session.get("lang", "ky")]["category_added"])
        except sqlite3.IntegrityError:
            flash("Бул категория бар." if session.get("lang") == "ky" else "Такая категория уже есть.")
    return redirect(url_for("admin"))

@app.post("/admin/categories/<int:category_id>/delete")
def admin_delete_category(category_id):
    if not session.get("admin"):
        return redirect(url_for("admin"))
    with db() as conn:
        conn.execute("UPDATE products SET category_id=NULL WHERE category_id=?", (category_id,))
        conn.execute("DELETE FROM categories WHERE id=?", (category_id,))
    return redirect(url_for("admin"))

@app.post("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("home"))

init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
