from app.extensions import db
from flask_login import UserMixin

class User(db.Model, UserMixin):

    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slots = db.relationship('Slot')
    password = db.Column(db.String(100), nullable=False)
    is_admin = db.Column(db.Boolean,  nullable=False, default=False)