from flask import request, session
from flask_restful import Resource

from config import app, db, api
from models import User, Note


def get_current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return db.session.get(User, user_id)


class Signup(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}
        username = data.get("username")
        password = data.get("password")


        if not username or not password:
            return {"error": "Username and password are required."}, 422

        if User.query.filter_by(username=username).first():
            return {"error": "That username is already taken."}, 422

        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        session["user_id"] = user.id
        return user.to_dict(), 201

class Login(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}
        username = data.get("username")
        password = data.get("password")

        user = User.query.filter_by(username=username).first()

        if user is None or not user.check_password(password or ""):
            return{"error": "Invalid username or password."}, 401

        session["user_id"] = user.id
        return user.to_dict(), 200


class Logout(Resource):
    def delete(self):
        session.pop("user_id", None)
        return "", 204


class CheckSession(Resource):
    def get(self):
        user = get_current_user()
        if user is None:
            return {"error": "Unauthorized"}, 401
        return user.to_dict(), 200

api.add_resource(Signup, "/signup")
api.add_resource(Login, "/login")
api.add_resource(Logout, "/logout")
api.add_resource(CheckSession, "/check_session")
if __name__ == "__main__":
    app.run(port=5555, debug=True)