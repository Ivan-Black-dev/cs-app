from flask import Blueprint, request, render_template, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user
from app.models.user import User
from app.models.room import Room

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@main_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        name = request.form.get('name')
        password = request.form.get('password')
        
        if name is None:
            flash('Ошибка входа, попробуйте позже', 'error')
            return redirect(url_for('main.login'))
        
        if password is None:
            flash('Ошибка входа, попробуйте позже', 'error')
            return redirect(url_for('main.login'))
        
        user = User.query.filter_by(name=name).first()
        if user is None:
            flash('Неверное имя пользователя или пароль', 'error')
            return redirect(url_for('main.login'))
        
        if user.check_password(password):
            login_user(user)
            if user.is_admin:
                return redirect(url_for('admin.index'))
            return redirect(url_for('user.index'))
        else:
            flash('Неверное имя пользователя или пароль', 'error')
            return redirect(url_for('main.login'))
    else:
        return render_template('main/login.html')
    
@main_bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.login'))

@main_bp.route('/room')
def room_data():
    room_id = request.args.get('room_id')
    if room_id is None:
        return jsonify({
            'ok': False,
            'message': 'Error: room_id required'
        }), 400

    try:
        room_id = int(room_id)
    except ValueError:
        return jsonify({
            'ok': False,
            'message': 'Error: room_id must be integer'
        }), 400
    
    room = Room.query.get(room_id)
    
    if room is None:
        return jsonify({
            'ok': False,
            'message': 'Error: room does not exist'
        })
    
    answer = {
        'description': room.description,
        'price': room.price,
        'slots': []
    }

    for slot in room.slots:
        answer['slots'].append({
            'start_time': slot.start_time,
            'end_time': slot.end_time,
            'status': 'available' if slot.user_id is None else 'booked'
        })
    
    return jsonify(answer), 200