from getpass import getpass

from sqlalchemy import select

from database import SessionLocal
from models import User
from security import hash_password


if __name__ == "__main__":
    email = input("Admin email: ").strip().lower()
    password = getpass("Admin password: ")

    if "@" not in email or not 12 <= len(password) <= 128:
        raise SystemExit(
            "Use a valid email and a password of 12–128 characters."
        )

    with SessionLocal() as db:
        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            raise SystemExit("Email already exists.")

        admin = User(
            email=email,
            password_hash=hash_password(password),
            role="admin"
        )

        db.add(admin)
        db.commit()

        print("Admin account created.")