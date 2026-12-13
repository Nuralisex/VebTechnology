import argparse

from sqlalchemy import update

from app.db.session import SessionLocal
from app.models.user import User


def main() -> None:
    parser = argparse.ArgumentParser(description="Grant administrator access to an existing user")
    parser.add_argument("email", help="Email address of an already registered account")
    email = parser.parse_args().email.casefold()

    with SessionLocal.begin() as session:
        result = session.execute(
            update(User).where(User.email == email).values(role="admin")
        )
        if result.rowcount != 1:
            raise SystemExit("User not found; register the account before promoting it")
    print(f"Administrator role granted to {email}")


if __name__ == "__main__":
    main()
