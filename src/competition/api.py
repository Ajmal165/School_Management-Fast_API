from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from src.competition import model, schemas
from src.competition.permission import teachers_admin
from src.user.model import User


Router = APIRouter(prefix="/competition", tags=["Competitions"])


@Router.post("/")
def add_competition(
    request: schemas.Competition,
    user_db: tuple[User, Session] = Depends(teachers_admin),
):
    user, db = user_db
    competition = model.Competition(**request.model_dump(), user_id=user.id)
    db.add(competition)
    db.commit()
    db.refresh(competition)
    return competition


@Router.get("/")
def get_all(request: schemas.Competition, db: Session = Depends(get_db)):
    games = db.query(model.Competition).all()
    return games


@Router.get("/{id:int}")
def selected_competition(
    id: int, request: schemas.Competition, db: Session = Depends(get_db)
):
    selected = db.query(model.Competition).filter(model.Competition.id == id).first()
    if not selected:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Competition has not found",
        )
    return selected


@Router.put("/{id:int}")
def update(id: int, request: schemas.Competition, db: Session = Depends(get_db)):
    selected = db.query(model.Competition).filter(model.Competition.id == id).first()
    for key, value in request.model_dump().items():
        setattr(selected, key, value)

    if not selected:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Competition has not found",
        )

    db.commit()
    return "Update"


@Router.delete("/{id:int}")
def destroy(id: int, db: Session = Depends(get_db)):
    deleted = (
        db.query(model.Competition)
        .filter(model.Competition.id == id)
        .delete(synchronize_session=False)
    )
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Competition does not exist",
        )

    db.commit()
    return "Done"
