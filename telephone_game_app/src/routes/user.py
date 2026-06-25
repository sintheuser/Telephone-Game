import logging

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from src.models.user import User, db

user_bp = Blueprint('user', __name__)
logger = logging.getLogger(__name__)

@user_bp.route('/users', methods=['GET'])
def get_users():
    try:
        users = User.query.all()
        return jsonify([user.to_dict() for user in users])
    except Exception:
        logger.exception("Failed to fetch users")
        return jsonify({'error': 'Failed to retrieve users.'}), 500

@user_bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({'error': 'Request body must be valid JSON.'}), 400

    username = data.get('username')
    email = data.get('email')
    if not username or not email:
        return jsonify({'error': "'username' and 'email' are required fields."}), 400

    user = User(username=username, email=email)
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'A user with that username or email already exists.'}), 409
    except Exception:
        db.session.rollback()
        logger.exception("Failed to create user")
        return jsonify({'error': 'Failed to create user.'}), 500

    return jsonify(user.to_dict()), 201

@user_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = User.query.get_or_404(user_id)

    data = request.get_json(silent=True)
    if data is None:
        return jsonify({'error': 'Request body must be valid JSON.'}), 400

    user.username = data.get('username', user.username)
    user.email = data.get('email', user.email)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'A user with that username or email already exists.'}), 409
    except Exception:
        db.session.rollback()
        logger.exception("Failed to update user %d", user_id)
        return jsonify({'error': 'Failed to update user.'}), 500

    return jsonify(user.to_dict())

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    try:
        db.session.delete(user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        logger.exception("Failed to delete user %d", user_id)
        return jsonify({'error': 'Failed to delete user.'}), 500

    return '', 204
