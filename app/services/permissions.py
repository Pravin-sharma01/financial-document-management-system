from fastapi import Depends
from sqlalchemy.orm import Session

from app.database.dependencies import get_db

from app.database.models import (
    Role,
    UserRole
)

from app.auth.dependencies import (
    get_current_user
)

def require_role(role_name):

    def checker(
        current_user=Depends(
            get_current_user
        ),
        db: Session = Depends(get_db)
    ):

        roles = (
            db.query(Role.name)
            .join(
                UserRole,
                Role.id == UserRole.role_id
            )
            .filter(
                UserRole.user_id ==
                current_user.id
            )
            .all()
        )

        role_names = [
            role[0]
            for role in roles
        ]

        if role_name not in role_names:
            raise Exception(
                "Permission Denied"
            )

        return current_user

    return checker