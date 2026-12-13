from typing import Any

from ..entities.user import User
from ..services.user_service import UserService


class UserController:
    def __init__(self, service: UserService) -> None:
        self.service = service

    def profile(self, user: User) -> dict[str, Any]:
        return {"id": user.id, "email": user.email, "name": user.name}

    def delete(self, user: User) -> None:
        self.service.delete(user)
