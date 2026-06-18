from flask import Blueprint, request, jsonify, render_template, redirect, url_for
from flask_login import login_user
from app.models.user import User

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('main/index.html')

@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        name = request.form.get('name')
        password = request.form.get('password')
        
        if name is None:
            return jsonify({
                'ok': False,
                'message': 'Error: name is reqired'
            }), 400
        
        if password is None:
            return jsonify({
                'ok': False,
                'message': ' Error: password is reqired'
            }), 400
        
        user = User.query.filter_by(name=name).first()
        if user:
            login_user(user)
            if user.is_admin:
                return redirect(url_for('admin.index'))
            return redirect(url_for('user.index'))

        return jsonify({
            'ok': False,
            'message': 'Error: incorect username or password'
        }), 401
    else:
        return render_template('main/login.html')