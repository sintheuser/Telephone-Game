import os
import re
from functools import wraps

from flask import Blueprint, jsonify, request

from src.models.user import User, db

user_bp = Blueprint('user', __name__)

MAX_USERNAME_LENGTH = 80
MAX_EMAIL_LENGTH = 120
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')


def require_api_key(f):
    """Require a valid API key for access to user management endpoints."""
    @wraps(f)
    def decorated(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        expected_key = os.environ.get('API_KEY')
        if not expected_key:
            return jsonify({'error': 'Server misconfiguration: API key not set'}), 500
        if not api_key or api_key != expected_key:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated


def validate_user_data(data, require_all=True):
    """Validate user input data. Returns (cleaned_data, error_response)."""
    if data is None:
        return None, (jsonify({'error': 'Request body must be JSON'}), 400)

    username = data.get('username')
    email = data.get('email')

    if require_all:
        if not username or not email:
            return None, (jsonify({'error': 'Both username and email are required'}), 400)

    errors = []
    if username is not None:
        if not isinstance(username, str) or len(username.strip()) == 0:
            errors.append('Username must be a non-empty string')
        elif len(username) > MAX_USERNAME_LENGTH:
            errors.append(f'Username must be at most {MAX_USERNAME_LENGTH} characters')
    if email is not None:
        if not isinstance(email, str) or not EMAIL_REGEX.match(email):
            errors.append('A valid email address is required')
        elif len(email) > MAX_EMAIL_LENGTH:
            errors.append(f'Email must be at most {MAX_EMAIL_LENGTH} characters')

    if errors:
        return None, (jsonify({'error': '; '.join(errors)}), 400)

    return data, None


@user_bp.route('/users', methods=['GET'])
@require_api_key
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])


@user_bp.route('/users', methods=['POST'])
@require_api_key
def create_user():
    data, error = validate_user_data(request.json, require_all=True)
    if error:
        return error

    user = User(username=data['username'].strip(), email=data['email'].strip())
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@user_bp.route('/users/<int:user_id>', methods=['GET'])
@require_api_key
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())


@user_bp.route('/users/<int:user_id>', methods=['PUT'])
@require_api_key
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data, error = validate_user_data(request.json, require_all=False)
    if error:
        return error

    if 'username' in data:
        user.username = data['username'].strip()
    if 'email' in data:
        user.email = data['email'].strip()
    db.session.commit()
    return jsonify(user.to_dict())


@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
@require_api_key
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return '', 204
