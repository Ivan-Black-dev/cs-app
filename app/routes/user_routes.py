from flask import Blueprint, render_template
from app.models.user import User

user_bp = Blueprint("user", __name__, url_prefix='/user')

@user_bp.route("/")
def index():
    return render_template('user/index.html')