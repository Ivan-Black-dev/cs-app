from flask import Blueprint, render_template, abort, request, redirect, url_for, flash
from app.extensions import db
from flask_login import current_user
from app.models.slot import Slot
from app.models.room import Room
from app.models.user import User
from datetime import datetime
from sqlalchemy.exc import SQLAlchemyError

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.before_request
def restrict_admin():
    if not current_user.is_authenticated:
        abort(401)

    if not current_user.is_admin:
        abort(403)

@admin_bp.route('/')
def index():
    return render_template('admin/index.html', rooms=Room.query.all(), users=User.query.all())

@admin_bp.route('/add_slot', methods=['post'])
def add_slot():
    room_id = request.form.get('room_id')        
    if room_id is None:
        flash('Не удалось добавить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    try:
        room_id = int(room_id)
    except ValueError:
        flash('Не удалось добавить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    
    start_time_raw = request.form.get('start_time')
    if start_time_raw is None:
        flash('Не удалось добавить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    try:
        start_time = datetime.fromisoformat(start_time_raw)
    except ValueError:
        flash('Не удалось добавить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    end_time_raw = request.form.get('end_time')
    if end_time_raw is None:
        flash('Не удалось добавить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    try:
        end_time = datetime.fromisoformat(end_time_raw)
    except ValueError:
        flash('Не удалось добавить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))

    if end_time <= start_time:
        flash('Время конца слота должно быть больше времени начала слота', 'error')
        return redirect(url_for('admin.index'))
    
    room = Room.query.get(room_id)
    if room is None:
        flash('Не удалось добавить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    conflict = Slot.query.filter(
        Slot.room_id==room.id,
        Slot.start_time < end_time,
        Slot.end_time > start_time
    ).first()

    if conflict:
        flash('Слот перескается с другим слотом', 'error')
        return redirect(url_for('admin.index'))

    new_slot = Slot(
        room_id=room_id,
        start_time=start_time,
        end_time=end_time)
    
    try:
        db.session.add(new_slot)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash('Не удалось добавить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))

    flash('Слот добавлен', 'success')
    return redirect(url_for('admin.index'))
    
@admin_bp.route('/delete_slot', methods=['POST'])
def delete_slot():
    id = request.form.get('id')
    if id is None:
        flash('Не удалось удалить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    try:
        id = int(id)
    except ValueError:
        flash('Не удалось удалить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    slot = Slot.query.get(id)

    try:
        db.session.delete(slot)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash('Не удалось удалить слот, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
        
    flash('Слот удалён', 'success')
    return redirect(url_for('admin.index'))
    
@admin_bp.route('/add_room', methods=['POST'])
def add_room():
    description = request.form.get('description')
    if description is None:
        flash('Не удалось добавить команту, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))


    price = request.form.get('price')
    if price is None:
        flash('Не удалось добавить команту, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    try:
        price = int(price)
    except ValueError:
        flash('Цена должна быть целым числом', 'error')
        return redirect(url_for('admin.index'))

    new_room = Room(
        description=description,
        price=price)
    
    try:
        db.session.add(new_room)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash('Не удалось добавить команту, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))

    flash('Комната добавленна', 'success')
    return redirect(url_for('admin.index'))
    
@admin_bp.route('/delete_room', methods=['POST'])
def delete_room():
    room_id = request.form.get('room_id')

    if room_id is None:
        flash('Не получилось удалить команту, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    try:
        room_id = int(room_id)
    except ValueError:
        flash('Не получилось удалить команту, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    room = Room.query.get(room_id)
    try:    
        Slot.query.filter(Slot.room_id == room.id).delete()
        db.session.delete(room)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash('Не получилось удалить команту, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))

    flash('Комната удалена', 'success')
    return redirect((url_for('admin.index')))

@admin_bp.route('/add_user', methods=['POST'])
def add_user():
    name = request.form.get('name')
    if name is None:
        flash('Ошибка создания пользователя, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    password = request.form.get('password')
    if password is None:
        flash('Ошибка создания пользователя, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    is_admin = True if request.form.get('is_admin') == 'on' else False
    
    conflict = User.query.filter(User.name == name).first()

    if conflict is not None:
        flash('Имя пользователя занято', 'error')
        return redirect(url_for('admin.index'))
    
    new_user = User(name=name, is_admin=is_admin)
    new_user.set_password(password)

    try:
        db.session.add(new_user)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash('Ошибка создания пользователя, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    

    flash('Пользователь создан', 'success')
    return redirect(url_for('admin.index'))
    

@admin_bp.route('/delete_user', methods=['POST'])
def delete_user():
    user_id = request.form.get('user_id')
    if user_id is None:
        flash('Ошибка удаления пользователя, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    try:
        user_id = int(user_id)
    except ValueError:
        flash('Ошибка удаления пользователя, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    user = User.query.get(user_id)
    if user is None:
        flash('Ошибка удаления пользователя, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))

    try:
        Slot.query.filter(Slot.user_id==user.id).update({'user_id': None})
        db.session.delete(user)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash('Ошибка удаления пользователя, попробуйте позже', 'error')
        return redirect(url_for('admin.index'))
    
    flash('Пользователь удалён', 'success')
    return redirect(url_for('admin.index'))
    
