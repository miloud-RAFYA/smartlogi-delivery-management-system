import sys
from getpass import getpass

from pydantic import ValidationError

from app.core.database import SessionLocal
from app.modules.users.model import UserRole
from app.modules.users.schema import UserCreate
from app.modules.users.service import (
    EmailAlreadyExistsError,
    InitialManagerAlreadyExistsError,
    UserService,
)


def main() -> int:
    email = input("Manager email: ").strip()
    password = getpass("Manager password: ")
    password_confirmation = getpass("Confirm manager password: ")

    if password != password_confirmation:
        print("Passwords do not match.", file=sys.stderr)
        return 2

    try:
        user_data = UserCreate(
            email=email,
            password=password,
            role=UserRole.MANAGER,
        )
    except ValidationError:
        print("Invalid manager email or password.", file=sys.stderr)
        return 2

    try:
        with SessionLocal() as session:
            UserService(session).create_initial_manager(
                email=user_data.email,
                password=user_data.password,
            )
    except InitialManagerAlreadyExistsError:
        print("An initial manager account already exists.", file=sys.stderr)
        return 1
    except EmailAlreadyExistsError:
        print("This email address is already in use.", file=sys.stderr)
        return 1

    print("Initial MANAGER account created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
