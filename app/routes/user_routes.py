from flask import Blueprint, render_template, abort, request, redirect, url_for, flash
from app.extensions import db
from app.models.slot import Slot
from app.models.room import Room
from flask_login import current_user
from sqlalchemy.exc import SQLAlchemyError

user_bp = Blueprint("user", __name__, url_prefix='/user')

@user_bp.before_request
def check_login():
    if not current_user.is_authenticated:
        abort(401)

@user_bp.route("/")
def index():
    rooms = Room.query.all()
    user_slots = Slot.query.filter(Slot.user_id == current_user.id).all()
    return render_template('user/index.html', rooms=rooms, user_slots=user_slots)

@user_bp.route("/book", methods=['POST'])
def book():
    slot_id = request.form.get('slot_id')

    if slot_id is None:
        flash('Ошибка, попробуйте позже', 'error')
        return redirect(url_for('user.index'))
    try:
        slot_id = int(slot_id)
    except ValueError:

        flash('Ошибка, попробуйте позже!!!', 'error')
        return redirect(url_for('user.index'))
    
    slot = Slot.query.get(slot_id)

    if slot is None:

        flash('Ошибка, попробуйте позже', 'error')
        return redirect(url_for('user.index'))
        
    if slot.user_id is not None:

        flash('Ошибка, попробуйте позже', 'error')
        return redirect(url_for('user.index'))
    
    slot.user_id = current_user.id
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash('Ошибка, попробуйте позже', 'error')
        return redirect(url_for('user.index'))
    flash('Слот забронирован!', 'success')
    return redirect(url_for('user.index'))
    
@user_bp.route('/unbook', methods=['POST'])
def unbook():
    slot_id = request.form.get('slot_id')

    if slot_id is None:
        flash('Ошибка, попробуйте позже', 'error')
        return redirect(url_for('user.index'))
    try:
        slot_id = int(slot_id)
    except ValueError:
        flash('Ошибка, попробуйте позже!!!', 'error')
        return redirect(url_for('user.index'))
    
    slot = Slot.query.get(slot_id)

    if slot is None:

        flash('Ошибка, попробуйте позже', 'error')
        return redirect(url_for('user.index'))
    
    if slot.user_id != current_user.id:
        flash('Вы не можете освободить не свой слот!', 'error')
        return redirect(url_for('user.index'))

    slot.user_id = None
    
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        flash('Ошибка, попробуйте позже', 'error')
        return redirect(url_for('user.index'))
    flash('Слот забронирован!', 'success')
    return redirect(url_for('user.index'))
        
        
