import uuid

from sqlmodel import select

from app.models.permission.role_table import Role
from app.models.user.user_table import User
from app.repositories.repository import RepositoryAbstract


class UserRepository(RepositoryAbstract[User]):
    def get_all(self) -> list[User]:
        """
        Retrieves all users from the database.

        This method constructs a SQL SELECT statement to query all records from
        the `User` table and returns them as a list.

        Returns:
        - list[User]: A list of User instances retrieved from the database.
        """
        statement = select(User)
        users = list(self.session.exec(statement).all())

        return users

    def get_user_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        user = self.session.exec(statement).first()

        return user

    def get_by_id(self, id: uuid.UUID) -> User | None:
        return self.session.get(User, id)

    def add(self, user: User) -> User:
        self.session.add(user)
        self.session.commit()

        return user

    def active_user(self, user: User) -> User:
        user.is_active = True
        self.session.commit()

        return user

    # Roles
    def get_all_roles(self) -> list[Role]:
        statement = select(Role)
        users = list(self.session.exec(statement).all())

        return users

    def get_role_by_name(self, name: str) -> Role | None:
        statement = select(Role).where(Role.name == name)
        user = self.session.exec(statement).first()

        return user

    def get_role_by_id(self, id: uuid.UUID) -> Role | None:
        return self.session.get(Role, id)

    def delete_user(self, user: User) -> None:
        self.session.delete(user)
        self.session.commit()

        return None
