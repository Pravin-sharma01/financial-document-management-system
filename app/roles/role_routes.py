from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db
from app.database.models import Role, UserRole

from app.schemas.role import (
    RoleCreate,
    AssignRole
)

router = APIRouter()


@router.post("/create")
def create_role(
    role: RoleCreate,
    db: Session = Depends(get_db)
):

    new_role = Role(
        name=role.name
    )

    db.add(new_role)
    db.commit()

    return {
        "message": "Role Created"
    }


@router.post("/assign")
def assign_role(
    data: AssignRole,
    db: Session = Depends(get_db)
):

    assignment = UserRole(
        user_id=data.user_id,
        role_id=data.role_id
    )

    db.add(assignment)
    db.commit()

    return {
        "message": "Role Assigned"
    }


@router.get("/user/{id}/roles")
def get_user_roles(
    id: int,
    db: Session = Depends(get_db)
):

    roles = (
        db.query(Role.name)
        .join(
            UserRole,
            Role.id == UserRole.role_id
        )
        .filter(
            UserRole.user_id == id
        )
        .all()
    )

    return [role[0] for role in roles]