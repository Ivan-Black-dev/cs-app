from app.extensions import db
from flask_login import UserMixin
import hashlib

class User(db.Model, UserMixin):

    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slots = db.relationship('Slot', backref='user')
    password = db.Column(db.String(64), nullable=False)
    is_admin = db.Column(db.Boolean,  nullable=False, default=False)

    def set_password(this, password):
        this.password = hashlib.sha256(f'{password}{this.name}'.encode()).hexdigest()

    def check_password(this, password):
        hash = hashlib.sha256(f'{password}{this.name}'.encode()).hexdigest()
        return this.password == hash