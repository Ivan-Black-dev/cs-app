from app.extensions import db

class Room(db.Model):
    
    __tablename__ = 'rooms'

    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Integer, nullable=False)
    slots = db.relationship('Slot', backref='room')