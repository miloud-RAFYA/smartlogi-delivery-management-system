from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.modules.clients.model import Client
from app.modules.users.model import User, UserRole
from app.modules.users.repository import UserRepository


class UserError(Exception):
    pass


class EmailAlreadyExistsError(UserError):
    pass


class InvalidCredentialsError(UserError):
    pass


class InvalidRoleLinkError(UserError):
    pass


class ProfileAlreadyLinkedError(UserError):
    pass


class InitialManagerAlreadyExistsError(UserError):
    pass


class UserRegistrationError(UserError):
    pass


class UserService:
    def __init__(self, session: Session):
        self.session = session
        self.repository = UserRepository(session)

    def create_user(
        self,
        email: str,
        password: str,
        role: UserRole,
        client_id: int | None = None,
        delivery_id: int | None = None,
    ) -> User:

        email = email.lower()

        if self.repository.get_by_email(email):
            raise EmailAlreadyExistsError("This email address is already in use.")

        if role == UserRole.MANAGER:
            if client_id is not None or delivery_id is not None:
                raise InvalidRoleLinkError(
                    "A manager cannot be linked to a client or delivery."
                )

        elif role == UserRole.CLIENT:
            if client_id is None or delivery_id is not None:
                raise InvalidRoleLinkError(
                    "A client must be linked only to a client record."
                )

            if not self.repository.client_exists(client_id):
                raise InvalidRoleLinkError("The client record does not exist.")

        elif role == UserRole.DELIVERY:
            if delivery_id is None or client_id is not None:
                raise InvalidRoleLinkError(
                    "A delivery must be linked only to a delivery record."
                )

            if not self.repository.delivery_exists(delivery_id):
                raise InvalidRoleLinkError("The delivery record does not exist.")

        user = User(
            email=email,
            hashed_password=hash_password(password),
            role=role,
            client_id=client_id,
            delivery_id=delivery_id,
        )

        try:
            self.repository.add(user)
            self.session.commit()
            self.session.refresh(user)

            return user

        except IntegrityError as error:
            self.session.rollback()
            if self.repository.get_by_email(email) is not None:
                raise EmailAlreadyExistsError(
                    "This email address is already in use."
                ) from error
            raise ProfileAlreadyLinkedError(
                "The client or delivery profile already has an account."
            ) from error

        except Exception:
            self.session.rollback()
            raise

    def create_initial_manager(self, email: str, password: str) -> User:
        self.repository.lock_manager_creation()

        if self.repository.manager_exists():
            self.session.rollback()
            raise InitialManagerAlreadyExistsError(
                "An initial manager account already exists."
            )

        try:
            return self.create_user(
                email=email,
                password=password,
                role=UserRole.MANAGER,
            )
        except EmailAlreadyExistsError:
            self.session.rollback()
            raise

    def register_client(
        self,
        email: str,
        password: str,
        last_name: str,
        first_name: str,
        phone: str,
        address: str | None,
    ) -> User:
        email = email.lower()
        if self.repository.get_by_email(email) is not None:
            raise EmailAlreadyExistsError("This email address is already in use.")

        client = Client(
            last_name=last_name,
            first_name=first_name,
            phone=phone,
            email=None,
            address=address,
        )
        user = User(
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.CLIENT,
        )

        try:
            return self.repository.add_client_account(client, user)
        except IntegrityError as error:
            self.session.rollback()
            if self.repository.get_by_email(email) is not None:
                raise EmailAlreadyExistsError(
                    "This email address is already in use."
                ) from error
            raise UserRegistrationError(
                "The client account could not be created."
            ) from error

    def authenticate(self, email: str, password: str) -> User:
        user = self.repository.get_by_email(email.lower())

        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError("Email or password is incorrect.")

        return user
    
    def get_user_by_id(self, user_id: int) -> User | None:
        return self.repository.get_by_id(user_id)