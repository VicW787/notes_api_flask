# Notes API (Flask Backend with Session Authentication)

## Description

This is a Flask REST API for a simple Notes app. People can sign up, log in and keep their own private notes.
What this does:

•	Sign up, log in, log out and stay logged in after a page refresh (session based)

•	Passwords are hashed with Flask-Bcrypt, so the real password is never saved

•	Full CRUD for notes (Create, Read, Update, Delete)

•	The list of notes is paginated

•	A user can only see and change their own notes as every notes route needs a login.

Tools used: Flask, Flask-RESTful, Flask-SQLAlchemy, Flask-Migrate, Flask-Bcrypt, Faker, SQLite.

## Project Structure
notes_api_flask/

|---Pipfile

|---README.md

|---server/

    |---config.py
    |---models.py
    |---app.py
    |---migrations/


## Installation
You need Python 3 and Pipenv.

1.Clone the repo and go into the folder:

`git clone https://github.com/VicW787/notes_api_flask.git
cd notes-api-flask`

2.Install the packages and open the virtual environment:

``pipenv install``

``pipenv shell``

3.Go into the server folder and tell Flask where the app is:

``cd server``

``export FLASK_APP=app.py``

4.Create the database tables:

``flask db upgrade``

(If the migrations folder does not exist yet, run flask db init, then flask db migrate -m "create users and notes tables", then flask db upgrade.)

5.Add the example data:

``python seed.py``

The seed file creates 3 users (alice, bob, carol), each with the password password123, and 8 notes for each user.


## Run the app
From the server folder:
``python app.py``

The API runs at http://127.0.0.1:5555

## Endpoints
All requests and responses use JSON.

### Authentication

| Method | Route | What it does | Success | Errors |
|--------|-------|--------------|---------|--------|
| POST   |`/signup`| Create a user and log them in. Body: `username`, `password` | 201 | 422 missing field or username taken |
| POST | `login` | Log in. Body: `username`, `password` | 200 | 401 wrong username or password |
| DELETE | `/logout` | Log out (clears the session) | 204 | none |
| GET | `/check_session` | Returns the logged-in user. Used to stay logged in on refresh | 200 | 401 not logged in |


### Notes (login required)
| Method | Route | What it Does | Success | Errors |
|--------|-------|--------------|---------|--------|
| GET | `/notes` | List the logged-in user's notes, paginated | 200 | 401 not logged in |
| POST | `/notes` | Create a note. Body: `title`, `content` | 200 | 401 not logged in, 422 missing field |
| PATCH | `/notes/<id>` | Update a note. Body: `title` and/or `content` | 200 | 401 not logged in, 403 not your note, 404 not found, 422 empty field |
| DELETE | `/notes/<id>` | Delete a note | 204 | 	401 not logged in, 403 not your note, 404 not found |

### Pagination
`GET /notes` accepts 2 optional query values:
(i) `page` (default1)
(ii) `per_page (default 5, maximum 50)

Example: `GET /otes?page=2&per_page=5`
Example response:
```
{
    "page": 2,
    "per_page": 5,
    "total": 8,
    "total_pages": 2,
    "notes": [
        {"id": 3, "title": "A title", "content": "Some text", "user_id": 1}
    ]
}
```
### Quick test with curl

The -c and -b options save and send the session cookie.
```
curl -c cookies.txt -X POST http://127.0.0.1:5555/login \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "password123"}'

curl -b cookies.txt "http://127.0.0.1:5555/notes?page=1&per_page=5"

```

### Database
> `users`: id, username (unique), password_hash

> `notes`: id, title, content, user_id (foreign key to users.id)

One user has many notes, and each note belongs to one user.