from flask import Blueprint, render_template, abort, request, jsonify, redirect, url_for
from app.extensions import db
from flask_login import current_user
from app.models.slot import Slot
from app.models.room import Room
from datetime import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.before_request
def restrict_admin():
    if not current_user.is_authenticated:
        abort(401)

    if not current_user.is_admin:
        abort(403)

@admin_bp.route('/')
def index():
    return render_template('admin/index.html', rooms=Room.query.all())

@admin_bp.route('/add_slot', methods=['post'])
def add_slot():
    if request.method == 'POST':

        room_id = request.form.get('room_id')        
        if room_id is None:
            return jsonify({
            'ok': False,
            'message': 'Error: room_id is reqired'
        }), 400
        try:
            room_id = int(room_id)
        except ValueError:
            return jsonify({
                'ok': False,
                'message': 'Error: Invalid room_id'
            }), 400
        
        
        start_time_raw = request.form.get('start_time')
        if start_time_raw is None:
            return jsonify({
            'ok': False,
            'message': 'Error: start_time is reqired'
        }), 400

        try:
            start_time = datetime.fromisoformat(start_time_raw)
        except ValueError:
            return jsonify({
                'ok': False,
                'message': 'Error: Invalid start_time format'
            }), 400
        
        end_time_raw = request.form.get('end_time')
        if end_time_raw is None:
            return jsonify({
            'ok': False,
            'message': 'Error: end_time is reqired'
        }), 400
        try:
            end_time = datetime.fromisoformat(end_time_raw)
        except ValueError:
            return jsonify({
                'ok': False,
                'message': 'Error: Invalid end_time format'
            }), 400

        if end_time <= start_time:
            return jsonify({
                'ok': False,
                'message': 'Error: end_time must be greater than start_time'
            }), 400
        
        room = Room.query.get(room_id)
        if room is None:
            return jsonify({
                'ok': False,
                'message': 'Error: room not found'
            }), 400
        
        conflict = Slot.query.filter(
            Slot.room_id==room.id,
            Slot.start_time < end_time,
            Slot.end_time > start_time
        ).first()

        if conflict:
            return jsonify({
                'ok': False,
                'message': f'Error: slot collision. Slot id is {conflict.id}'
            }), 409

        new_slot = Slot(
            room_id=room_id,
            start_time=start_time,
            end_time=end_time
        )
        db.session.add(new_slot)
        db.session.commit()
        return redirect(url_for('admin.index'))
    
@admin_bp.route('/delete_slot', methods=['POST'])
def delete_slot():
    if request.method == 'POST':
        id = request.form.get('id')
        slot = Slot.query.get(id)
        db.session.delete(slot)
        db.session.commit()
        return redirect(url_for('admin.index'))
    
@admin_bp.route('/add_room', methods=['POST'])
def add_room():
    if request.method == 'POST':
        description = request.form.get('description')
        if description is None:
            return jsonify({
                'ok': False,
                'message': 'Error: description is reqired'
            }), 400


        price = request.form.get('price')
        if price is None:
            return jsonify({
                'ok': False,
                'message': 'Error: price is reqired'
            }), 400
        try:
            price = int(price)
        except ValueError:
            return jsonify({
                'ok': False,
                'message': 'Erorr: price must be integer'
            }), 400   

        new_room = Room(
            description=description,
            price=price
                        )
        
        db.session.add(new_room)
        db.session.commit()
        return redirect(url_for('admin.index'))