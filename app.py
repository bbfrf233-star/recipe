from flask import Flask, render_template, request, redirect, flash, session
from models.database import db
from models.models import Cuisine, User, Recipe
from werkzeug.security import check_password_hash
from functools import wraps
from werkzeug.security import generate_password_hash

import os
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.config["SECRET_KEY"] = "my_secret_key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///recipes.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["UPLOAD_FOLDER"] = "static/uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

db.init_app(app)

with app.app_context():
    db.create_all()


with app.app_context():
    cuisines = [
        "Казахская",
        "Итальянская",
        "Японская"
    ]

    for name in cuisines:
        if not Cuisine.query.filter_by(name=name).first():
            db.session.add(Cuisine(name=name))

    db.session.commit()

    kazakh = Cuisine.query.filter_by(name="Казахская").first()
    italian = Cuisine.query.filter_by(name="Итальянская").first()
    japanese = Cuisine.query.filter_by(name="Японская").first()

    recipes = [
        Recipe(title="Бешбармак", description="Традиционное казахское блюдо из мяса и теста", cook_time=120, cuisine_id=kazakh.id),
        Recipe(title="Баурсаки", description="Казахские жареные кусочки теста", cook_time=40, cuisine_id=kazakh.id),
        Recipe(title="Куырдак", description="Традиционное блюдо из мяса и картофеля", cook_time=60, cuisine_id=kazakh.id),

        Recipe(title="Пицца", description="Итальянская пицца с сыром и томатным соусом", cook_time=45, cuisine_id=italian.id),
        Recipe(title="Паста Карбонара", description="Итальянская паста с сыром", cook_time=30, cuisine_id=italian.id),
        Recipe(title="Лазанья", description="Итальянское блюдо из теста, мяса и сыра", cook_time=70, cuisine_id=italian.id),

        Recipe(title="Суши", description="Японское блюдо из риса и начинки", cook_time=40, cuisine_id=japanese.id),
        Recipe(title="Рамен", description="Японский суп с лапшой", cook_time=50, cuisine_id=japanese.id),
        Recipe(title="Онигири", description="Японские рисовые шарики с начинкой", cook_time=25, cuisine_id=japanese.id)
    ]

    for recipe in recipes:
        if not Recipe.query.filter_by(title=recipe.title).first():
            db.session.add(recipe)

    db.session.commit()



def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Сначала войдите в аккаунт")
            return redirect("/login")

        return f(*args, **kwargs)

    return decorated_function


@app.route("/")
def index():
    recipes = Recipe.query.all()
    cuisines = Cuisine.query.all()
    return render_template("index.html", recipes=recipes, cuisines=cuisines)

@app.route("/recipe/<int:id>")
def recipe_detail(id):
    recipe = Recipe.query.get_or_404(id)
    return render_template("recipe.html", recipe=recipe)

@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_recipe(id):
    recipe = Recipe.query.get_or_404(id)
    if recipe.user_id != session["user_id"]:
        flash("Вы не можете редактировать чужой рецепт")
        return redirect("/")

    if request.method == "POST":
        recipe.title = request.form["title"]
        recipe.description = request.form["description"]
        recipe.cook_time = int(request.form["cook_time"])
        recipe.cuisine_id = int(request.form["cuisine_id"])

        db.session.commit()

        flash("Рецепт успешно изменён")
        return redirect("/recipe/" + str(recipe.id))

    cuisines = Cuisine.query.all()

    return render_template("edit.html", recipe=recipe, cuisines=cuisines)


@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete_recipe(id):
    recipe = Recipe.query.get_or_404(id)

    if recipe.user_id != session["user_id"]:
        flash("Вы не можете удалить чужой рецепт")
        return redirect("/")

    if recipe.photo:
        photo_path = os.path.join(app.config["UPLOAD_FOLDER"], recipe.photo)

        if os.path.exists(photo_path):
            os.remove(photo_path)

    db.session.delete(recipe)
    db.session.commit()

    flash("Рецепт удалён")

    return redirect("/")


@app.route("/new", methods=["GET", "POST"])
@login_required
def new_recipe():
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        cook_time = request.form["cook_time"]
        cuisine_id = request.form["cuisine_id"]

        photo = request.files["photo"]
        photo_filename = None

        if photo and photo.filename:
            photo_filename = str(uuid.uuid4()) + ".jpg"
            photo.save(os.path.join(app.config["UPLOAD_FOLDER"], photo_filename))

        recipe = Recipe(
            title=title,
            description=description,
            cook_time=int(cook_time),
            cuisine_id=int(cuisine_id),
            user_id=session["user_id"],
            photo=photo_filename
        )

        db.session.add(recipe)
        db.session.commit()

        return redirect("/")

    cuisines = Cuisine.query.all()
    return render_template("new.html", cuisines=cuisines)

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        password2 = request.form["password2"]

        if username == "":
            flash("Введите логин")
            return redirect("/register")

        if password != password2:
            flash("Пароли не совпадают")
            return redirect("/register")

        if len(password) < 6:
            flash("Пароль должен содержать минимум 6 символов")
            return redirect("/register")

        if User.query.filter_by(username=username).first():
            flash("Такой логин уже занят")
            return redirect("/register")

        hashed_password = generate_password_hash(password)

        user = User(
            username=username,
            password=hashed_password
        )

        db.session.add(user)
        db.session.commit()

        flash("Регистрация прошла успешно!")
        return redirect("/login")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            flash("Вы успешно вошли")
            return redirect("/")

        flash("Неправильный логин или пароль")
        return redirect("/login")

    return render_template("login.html")

@app.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)

    flash("Вы вышли из аккаунта")

    return redirect("/")

@app.route("/cuisine/<int:id>")
def cuisine_detail(id):
    cuisine = Cuisine.query.get_or_404(id)
    recipes = Recipe.query.filter_by(cuisine_id=id).all()

    return render_template("cuisine.html", cuisine=cuisine, recipes=recipes)

if __name__ == "__main__":
    app.run(debug=True)
