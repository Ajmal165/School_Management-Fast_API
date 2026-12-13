from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from src.competition import model, schemas
from src.competition.permission import teacher_dep
from src.entry.model import Entry
from src.user.deps import authenticated_user
from src.user.model import User

Router = APIRouter(prefix="/competition", tags=["Competitions"])


def _out(competition: model.Competition) -> schemas.CompetitionOut:
    creator = competition.creator
    creator_name = None
    if creator is not None:
        creator_name = f"{creator.firstname} {creator.lastname}".strip()
    return schemas.CompetitionOut(
        id=competition.id,
        name=competition.name,
        description=competition.description,
        start_date=schemas.as_date(competition.start_date),
        end_date=schemas.as_date(competition.end_date),
        prize=bool(competition.prize),
        user_id=competition.user_id,
        creator_name=creator_name,
    )


def _dates_ok(start_date, end_date) -> None:
    if end_date < start_date:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="End date must be on or after the start date",
        )


def _can_manage(user: User, competition: model.Competition) -> None:
    if user.user_type != "admin" and competition.user_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")


@Router.post("/", response_model=schemas.CompetitionOut)
def add_competition(
    request: schemas.Competition,
    user_db: tuple[User, Session] = teacher_dep,
):
    user, db = user_db
    _dates_ok(request.start_date, request.end_date)
    competition = model.Competition(**request.model_dump(), user_id=user.id)
    db.add(competition)
    db.commit()
    db.refresh(competition)
    return _out(competition)


@Router.get("/", response_model=list[schemas.CompetitionOut])
def get_all(user_db: authenticated_user):
    _user, db = user_db
    games = db.query(model.Competition).order_by(model.Competition.id.desc()).all()
    return [_out(game) for game in games]


@Router.get("/{id:int}", response_model=schemas.CompetitionOut)
def selected_competition(id: int, user_db: authenticated_user):
    _user, db = user_db
    selected = db.query(model.Competition).filter(model.Competition.id == id).first()
    if not selected:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Competition has not found"
        )
    return _out(selected)


@Router.put("/{id:int}", response_model=schemas.CompetitionOut)
def update(
    id: int,
    request: schemas.Competition,
    user_db: tuple[User, Session] = teacher_dep,
):
    user, db = user_db
    selected = db.query(model.Competition).filter(model.Competition.id == id).first()
    if not selected:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Competition has not found"
        )
    _can_manage(user, selected)
    _dates_ok(request.start_date, request.end_date)
    for key, value in request.model_dump().items():
        setattr(selected, key, value)
    db.commit()
    db.refresh(selected)
    return _out(selected)


@Router.delete("/{id:int}")
def destroy(
    id: int,
    user_db: tuple[User, Session] = teacher_dep,
):
    user, db = user_db
    selected = db.query(model.Competition).filter(model.Competition.id == id).first()
    if not selected:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Competition does not exist"
        )
    _can_manage(user, selected)
    db.query(Entry).filter(Entry.competition_id == id).delete(synchronize_session=False)
    db.delete(selected)
    db.commit()
    return {"message": "Done"}
