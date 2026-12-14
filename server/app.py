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


class Notelist(Resource):
    def get(self):
        user = get_current_user()
        if user is None:
            return {"error": "Unauthorized"}, 401

        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 5, type=int)
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 50:
            per_page = 5


        pagination = (
            Note.query.filter_by(user_id=user.id)
            .order_by(NOte.id.desc())
            .paginate(page=page, per_page=per_page, error_out=False)
        )

        return {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.pages,
            "notes": [note.to_dict() for note in pagination.items], 
        }, 200

    def post(self):
        user = get_current_user()
        if user is None:
            return {"error": "Unauthorized"}, 401

        data = request.get_json(silent=True) or {}
        title = data.get("title")
        content = data.get("content")

        if not title or not content:
            return {"error": "Title and content are required."}, 422

        note = Note(title=title, content=content, user_id=user.id)
        db.session.add(note)
        db.session.commit()
        return note.to_dict(), 201

class NoteDetail(Resource):
    def patch(self, id):
        user = get_current_user()
        if user is None:
            return {"error": "Unauthorized"}, 401

        note = db.session.get(Note, id)
        if note is None:
            return {"error": "Note not found."}, 404
        if note.user_id != user.id:
            return {"error": "Forbidden: note this belongs to another user."}, 403

        data = request.get_json(silent=True) or {}


        if "title" in data:
            if not data["title"]:
                return {"error": "Title cannot be empty."}, 422
            note.title = data["title"]
        if "content" in data:
            if not data["content"]:
                return{"error": "Content cannot be empty."}, 422
            note.content = data["content"]


        db.session.commit()
        return note.to_dict(), 200

    def delete(self, id):
        user = get_current_user()
        if user is None:
            return {"error": "Unauthorized"}, 401


        note = db.session.get(Note, id)
        if note is None:
            return {"error": "Note not found."}, 404
        if note.user_id != user_id:
            return {"error": "Forbidden: this note belongs to another user."}, 403

        db.session.delete(note)
        db.session.commit()
        return "", 204

api.add_resource(Notelist, "/notes")
api.add_resource(NoteDetail, "/notes/<int:id>")


if __name__ == "__main__":
    app.run(port=5555, debug=True)