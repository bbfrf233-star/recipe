from models.database import db

class Cuisine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    recipes = db.relationship("Recipe", backref="cuisine")

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    recipes = db.relationship("Recipe", backref="author")

class Recipe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    cook_time = db.Column(db.Integer, nullable=False)
    photo = db.Column(db.String(250))
    cuisine_id = db.Column(db.Integer, db.ForeignKey("cuisine.id"))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
