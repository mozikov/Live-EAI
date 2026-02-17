from fastapi import Depends, HTTPException, status

from app.infrastructure.security import get_current_user
from app.models.user.user_table import User


class UserAuthorizationService:
    def __init__(self, permissions_required: list[str]):
        self.permissions_required = permissions_required

    def __call__(self, user: User = Depends(get_current_user)) -> User:
        for permission_required in self.permissions_required:
            if permission_required not in self._get_user_permissions(user):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not enough permissions to access this resource",
                )

        return user

    def _get_user_permissions(self, user: User) -> list[str]:
        permissions = []
        for role in user.roles:
            for permission in role.permissions:
                permissions.append(permission.name)

        return permissions
