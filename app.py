from flask import Flask
from models.database import db
from models.models import Cuisine, User, Recipe
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

app.config["SECRET_KEY"] = "my_secret_key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///recipes.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()

with app.app_context():
    if Cuisine.query.count() == 0:
        cuisine = Cuisine(name="Казахская")
        db.session.add(cuisine)
        db.session.commit()

    if Recipe.query.count() == 0:
        recipe1 = Recipe(
            title="Бешбармак",
            description="Традиционное казахское блюдо из мяса и теста",
            cook_time=120,
            cuisine_id=1
        )

        recipe2 = Recipe(
            title="Баурсак",
            description="Казахские жареные кусочки теста",
            cook_time=40,
            cuisine_id=1
        )

        recipe3 = Recipe(
            title="Куырдак",
            description="Традиционное блюдо из мяса и картофеля",
            cook_time=60,
            cuisine_id=1
        )

        db.session.add(recipe1)
        db.session.add(recipe2)
        db.session.add(recipe3)
        db.session.commit()


@app.route("/")
def index():
    recipes = Recipe.query.all()
    return render_template("index.html", recipes=recipes)

@app.route("/recipe/<int:id>")
def recipe_detail(id):
    recipe = Recipe.query.get_or_404(id)
    return render_template("recipe.html", recipe=recipe)

@app.route("/new", methods=["GET", "POST"])
def new_recipe():
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        cook_time = request.form["cook_time"]
        cuisine_id = request.form["cuisine_id"]

        recipe = Recipe(
            title=title,
            description=description,
            cook_time=int(cook_time),
            cuisine_id=int(cuisine_id)
        )

        db.session.add(recipe)
        db.session.commit()

        return redirect("/")

    cuisines = Cuisine.query.all()
    return render_template("new.html", cuisines=cuisines)

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404

if __name__ == "__main__":
    app.run(debug=True)
