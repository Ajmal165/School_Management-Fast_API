import jwt
from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from src.user import model, schemas
from src.user.deps import authenticated_user, db_dep
from src.user.helper.password import hash_password, verify_password
from src.user.token import create_access_token, create_refresh_token, decode_token

Router = APIRouter(prefix="/user", tags=["User"])


def _claims(user: model.User) -> dict:
    return {
        "sub": user.username,
        "id": user.id,
        "email": user.email,
        "username": user.username,
        "user_type": user.user_type,
    }


@Router.post("/register")
def create_user(request: schemas.User, db: Session = db_dep):
    if request.user_type == schemas.UserType.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin registration is disabled",
        )

    existing_mail = (
        db.query(model.User).filter(model.User.email == request.email).first()
    )
    if existing_mail:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already registered"
        )

    existing_username = (
        db.query(model.User).filter(model.User.username == request.username).first()
    )
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Username already registered"
        )

    user = model.User(
        firstname=request.firstname,
        lastname=request.lastname,
        email=request.email,
        username=request.username,
        password=hash_password(request.password),
        birthdate=request.birthdate,
        user_type=request.user_type.value,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"email": user.email, "User": user.username}


@Router.post("/login")
def verify_user(request: schemas.Login, db: Session = db_dep):
    user = db.query(model.User).filter(model.User.email == request.email).first()
    if not user or not verify_password(request.password, user.password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")

    return {
        "name": user.firstname + " " + user.lastname,
        "email": user.email,
        "access_token": create_access_token(_claims(user)),
        "refresh_token": create_refresh_token(_claims(user)),
        "token_type": "Bearer",
        "user_type": user.user_type,
        "id": user.id,
    }


@Router.post("/refresh")
def refresh_session(request: schemas.Refresh, db: Session = db_dep):
    try:
        payload = decode_token(request.refresh_token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired") from None
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token") from None

    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(model.User).filter(model.User.id == payload.get("id")).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")

    return {
        "access_token": create_access_token(_claims(user)),
        "token_type": "Bearer",
    }


@Router.get("/me", response_model=schemas.ShowUser)
def current_user(user_db: authenticated_user):
    user, _db = user_db
    return user


@Router.get("/show/{id}", response_model=schemas.ShowUser)
def show_user(id: int, db: Session = db_dep):
    user = db.query(model.User).filter(model.User.id == id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="This user does not exist"
        )

    return user
