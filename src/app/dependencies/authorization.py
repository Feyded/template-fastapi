from app.dependencies.authentication import CurrentUser
from app.exceptions import ForbiddenError
from app.features.users.model import User


def require_role(allowed_roles: list[str]):
    def role_checker(
        current_user: CurrentUser,
    ) -> User:
        if current_user.role not in allowed_roles:
            raise ForbiddenError("You do not have permission to access this resource")

        return current_user

    return role_checker
