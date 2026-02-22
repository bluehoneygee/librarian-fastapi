from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.models.engine import get_db
from app.models.models import Member
from app.schema.member import MemberCreate, MemberResponse, MemberUpdate

members_router = APIRouter(prefix="/members", tags=["Members"])


@members_router.get("/", response_model=list[MemberResponse])
def get_members(db: Session = Depends(get_db)):
    query = select(Member)
    members = db.exec(query).all()
    return members


@members_router.get("/{id}", response_model=MemberResponse)
def get_member_by_id(id: int, db: Session = Depends(get_db)):
    member = db.get(Member, id)
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")
    return member


@members_router.post("/", response_model=MemberResponse, status_code=status.HTTP_201_CREATED)
def create_member(payload: MemberCreate, db: Session = Depends(get_db)):
    member = Member.model_validate(payload)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@members_router.put("/{id}", response_model=MemberResponse)
def update_member(id: int, payload: MemberUpdate, db: Session = Depends(get_db)):
    member = db.get(Member, id)
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")

    updates = payload.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(member, key, value)

    db.add(member)
    db.commit()
    db.refresh(member)
    return member


@members_router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_member(id: int, db: Session = Depends(get_db)):
    member = db.get(Member, id)
    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Member not found")

    db.delete(member)
    db.commit()
    return None
