from faker import Faker

from config import app, db
from models import User, Note

fake = Faker()

with app.app_context():
    print("Deleting old data...")
    Note.query.delete()
    User.query.delete()
    db.session.commit()


    print("Creating users...")
    users = []
    for name in ["alice", "bob", "carol"]:
        user = User(username=name)
        user.set_password("password123")
        db.session.add(user)
        users.append(user)
    db.session.commit()

    print("Creating notes...")
    for user in users:
        for _ in range(8):
            note = Note(
                title=fake.sentence(nb_words=4),
                content=fake.paragraph(nb_sentences=2),
                user_id=user.id,
            )
            db.session.add(note)
    db.session.commit()

    print("Done! Log in with alice, bob or carol (password: pasword123).")

