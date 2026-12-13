from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import Session

from src.competition.model import Competition
from src.competition.permission import student_dep
from src.competition.schemas import as_date
from src.entry import model, schemas
from src.user.deps import authenticated_user
from src.user.model import User

Router = APIRouter(prefix="/entry", tags=["Competition entry"])


def _out(entry: model.Entry) -> schemas.EntryOut:
    competition_name = entry.competition.name if entry.competition else None
    author_name = None
    if entry.creator is not None:
        author_name = f"{entry.creator.firstname} {entry.creator.lastname}".strip()
    return schemas.EntryOut(
        id=entry.id,
        name=entry.name,
        title=entry.title,
        description=entry.description,
        submission_date=entry.submission_date,
        competition_id=entry.competition_id,
        user_id=entry.user_id,
        competition_name=competition_name,
        author_name=author_name,
    )


def _visible(query, user: User):
    if user.user_type == "admin":
        return query
    if user.user_type == "teacher":
        return query.join(Competition).filter(Competition.user_id == user.id)
    return query.filter(model.Entry.user_id == user.id)


def _get_or_404(db: Session, entry_id: int) -> model.Entry:
    selected = db.query(model.Entry).filter(model.Entry.id == entry_id).first()
    if not selected:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry has not found"
        )
    return selected


def _can_manage(user: User, entry: model.Entry) -> None:
    if user.user_type != "admin" and entry.user_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")


def _competition_open(comp: Competition, submission_date) -> None:
    if as_date(comp.start_date) > submission_date:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This competition is not started",
        )
    if as_date(comp.end_date) < submission_date:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This competition is over",
        )


@Router.post("/", response_model=schemas.EntryOut)
def entry(
    request: schemas.Entry,
    user_db: tuple[User, Session] = student_dep,
):
    user, db = user_db
    comp = (
        db.query(Competition).filter(Competition.id == request.competition_id).first()
    )
    if not comp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Competition has not found"
        )
    _competition_open(comp, request.submission_date)

    created = model.Entry(
        name=request.name,
        title=request.title,
        description=request.description,
        submission_date=request.submission_date,
        user_id=user.id,
        competition_id=request.competition_id,
    )
    db.add(created)
    db.commit()
    db.refresh(created)
    return _out(created)


@Router.get("/", response_model=list[schemas.EntryOut])
def get_all_entries(user_db: authenticated_user):
    user, db = user_db
    query = _visible(db.query(model.Entry), user)
    rows = query.order_by(model.Entry.id.desc()).all()
    return [_out(row) for row in rows]


@Router.get("/{id}", response_model=schemas.EntryOut)
def selected_entry(id: int, user_db: authenticated_user):
    user, db = user_db
    selected = _get_or_404(db, id)
    allowed = _visible(db.query(model.Entry).filter(model.Entry.id == id), user).first()
    if not allowed:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permission Denied")
    return _out(selected)


@Router.put("/{id}", response_model=schemas.EntryOut)
def update_entry(
    id: int,
    request: schemas.Entry,
    user_db: tuple[User, Session] = student_dep,
):
    user, db = user_db
    selected = _get_or_404(db, id)
    _can_manage(user, selected)
    comp = (
        db.query(Competition).filter(Competition.id == request.competition_id).first()
    )
    if not comp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Competition has not found"
        )
    _competition_open(comp, request.submission_date)
    for key, value in request.model_dump().items():
        setattr(selected, key, value)
    db.commit()
    db.refresh(selected)
    return _out(selected)


@Router.delete("/{id}")
def destroy(
    id: int,
    user_db: tuple[User, Session] = student_dep,
):
    user, db = user_db
    selected = _get_or_404(db, id)
    _can_manage(user, selected)
    db.delete(selected)
    db.commit()
    return {"message": "Done"}
