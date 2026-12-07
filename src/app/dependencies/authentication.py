from typing import Annotated

import jwt
from fastapi import Depends
from jwt import InvalidTokenError

from app.core.security import ALGORITHM, AccessToken
from app.core.settings import settings
from app.dependencies.database import DbSession
from app.exceptions import UnauthorizedError
from app.features.users.model import User


async def get_current_user(
    token: AccessToken,
    db: DbSession,
) -> User:

    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[ALGORITHM],
        )

        subject = payload.get("sub")

        if subject is None:
            raise InvalidTokenError("Missing subject")

        user_id = int(subject)

    except InvalidTokenError, TypeError, ValueError:
        raise UnauthorizedError("Could not validate credentials")

    user = await db.get(User, user_id)

    if user is None:
        raise UnauthorizedError("Could not validate credentials")

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
