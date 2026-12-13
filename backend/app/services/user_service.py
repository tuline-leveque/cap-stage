from ..core.errors.exceptions import UnauthorizedError
from ..entities.user import User
from ..repositories.user_repository import UserRepository

SIMULATED_EMAIL = "lea@example.org"


class UserService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def current(self) -> User:
        user = self.users.by_email(SIMULATED_EMAIL)
        if not user:
            raise UnauthorizedError
        return user

    def delete(self, user: User) -> None:
        self.users.delete(user)
        self.users.commit()
