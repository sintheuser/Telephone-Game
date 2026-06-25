import sys
import os
import json

import pytest

# Add both the telephone_game_app directory and its src subdirectory to the path
# routes/user.py imports "from src.models.user import User, db"
_app_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'telephone_game_app')
sys.path.insert(0, _app_dir)
sys.path.insert(0, os.path.join(_app_dir, 'src'))

from flask import Flask
from flask_sqlalchemy import SQLAlchemy


@pytest.fixture
def app():
    """Create a test Flask application with in-memory SQLite database."""
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    from src.models.user import db, User
    db.init_app(app)

    from src.routes.user import user_bp
    app.register_blueprint(user_bp)

    with app.app_context():
        db.create_all()

    yield app

    with app.app_context():
        db.drop_all()


@pytest.fixture
def client(app):
    """Create a test client."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create a CLI test runner."""
    return app.test_cli_runner()


class TestUserModel:
    def test_user_creation(self, app):
        with app.app_context():
            from src.models.user import User, db
            user = User(username='testuser', email='test@example.com')
            db.session.add(user)
            db.session.commit()
            assert user.id is not None
            assert user.username == 'testuser'
            assert user.email == 'test@example.com'

    def test_user_repr(self, app):
        with app.app_context():
            from src.models.user import User
            user = User(username='testuser', email='test@example.com')
            assert repr(user) == '<User testuser>'

    def test_user_to_dict(self, app):
        with app.app_context():
            from src.models.user import User, db
            user = User(username='testuser', email='test@example.com')
            db.session.add(user)
            db.session.commit()
            user_dict = user.to_dict()
            assert user_dict['username'] == 'testuser'
            assert user_dict['email'] == 'test@example.com'
            assert 'id' in user_dict

    def test_user_unique_username(self, app):
        with app.app_context():
            from src.models.user import User, db
            user1 = User(username='testuser', email='test1@example.com')
            user2 = User(username='testuser', email='test2@example.com')
            db.session.add(user1)
            db.session.commit()
            db.session.add(user2)
            with pytest.raises(Exception):
                db.session.commit()

    def test_user_unique_email(self, app):
        with app.app_context():
            from src.models.user import User, db
            user1 = User(username='user1', email='test@example.com')
            user2 = User(username='user2', email='test@example.com')
            db.session.add(user1)
            db.session.commit()
            db.session.add(user2)
            with pytest.raises(Exception):
                db.session.commit()


class TestUserRoutes:
    def test_get_users_empty(self, client):
        response = client.get('/users')
        assert response.status_code == 200
        assert response.get_json() == []

    def test_create_user(self, client):
        response = client.post('/users',
                               data=json.dumps({'username': 'newuser', 'email': 'new@example.com'}),
                               content_type='application/json')
        assert response.status_code == 201
        data = response.get_json()
        assert data['username'] == 'newuser'
        assert data['email'] == 'new@example.com'
        assert 'id' in data

    def test_get_users_after_create(self, client):
        client.post('/users',
                    data=json.dumps({'username': 'user1', 'email': 'user1@example.com'}),
                    content_type='application/json')
        response = client.get('/users')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]['username'] == 'user1'

    def test_get_user_by_id(self, client):
        create_response = client.post('/users',
                                      data=json.dumps({'username': 'user1', 'email': 'user1@example.com'}),
                                      content_type='application/json')
        user_id = create_response.get_json()['id']
        response = client.get(f'/users/{user_id}')
        assert response.status_code == 200
        assert response.get_json()['username'] == 'user1'

    def test_get_user_not_found(self, client):
        response = client.get('/users/999')
        assert response.status_code == 404

    def test_update_user(self, client):
        create_response = client.post('/users',
                                      data=json.dumps({'username': 'user1', 'email': 'user1@example.com'}),
                                      content_type='application/json')
        user_id = create_response.get_json()['id']
        response = client.put(f'/users/{user_id}',
                              data=json.dumps({'username': 'updated_user', 'email': 'updated@example.com'}),
                              content_type='application/json')
        assert response.status_code == 200
        data = response.get_json()
        assert data['username'] == 'updated_user'
        assert data['email'] == 'updated@example.com'

    def test_update_user_partial(self, client):
        create_response = client.post('/users',
                                      data=json.dumps({'username': 'user1', 'email': 'user1@example.com'}),
                                      content_type='application/json')
        user_id = create_response.get_json()['id']
        response = client.put(f'/users/{user_id}',
                              data=json.dumps({'username': 'updated_user'}),
                              content_type='application/json')
        assert response.status_code == 200
        data = response.get_json()
        assert data['username'] == 'updated_user'
        assert data['email'] == 'user1@example.com'

    def test_update_user_not_found(self, client):
        response = client.put('/users/999',
                              data=json.dumps({'username': 'test'}),
                              content_type='application/json')
        assert response.status_code == 404

    def test_delete_user(self, client):
        create_response = client.post('/users',
                                      data=json.dumps({'username': 'user1', 'email': 'user1@example.com'}),
                                      content_type='application/json')
        user_id = create_response.get_json()['id']
        response = client.delete(f'/users/{user_id}')
        assert response.status_code == 204

        # Verify user is deleted
        get_response = client.get(f'/users/{user_id}')
        assert get_response.status_code == 404

    def test_delete_user_not_found(self, client):
        response = client.delete('/users/999')
        assert response.status_code == 404

    def test_create_multiple_users(self, client):
        client.post('/users',
                    data=json.dumps({'username': 'user1', 'email': 'user1@example.com'}),
                    content_type='application/json')
        client.post('/users',
                    data=json.dumps({'username': 'user2', 'email': 'user2@example.com'}),
                    content_type='application/json')
        response = client.get('/users')
        assert response.status_code == 200
        assert len(response.get_json()) == 2
