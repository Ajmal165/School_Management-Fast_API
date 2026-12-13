from typing import Annotated

import jwt
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from src.user.model import User
from src.user.token import decode_token

db_dep = Depends(get_db)


def _extract_token(authorization: str | None) -> str:
    if not authorization:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Authorization not found")
    parts = authorization.split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    if len(parts) == 1:
        return parts[0]
    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token")


def _authenticated_user(
    authorization: str = Header(),
    db: Session = db_dep,
) -> tuple[User, Session]:
    token = _extract_token(authorization)
    try:
        payload = decode_token(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token expired") from None
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token") from None

    if payload.get("type") == "refresh":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid token")

    user = None
    user_id = payload.get("id")
    if user_id:
        user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        username = payload.get("username") or payload.get("sub")
        if username:
            user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid User")
    return user, db


authenticated_user = Annotated[tuple[User, Session], Depends(_authenticated_user)]
