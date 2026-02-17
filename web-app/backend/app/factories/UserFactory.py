import uuid
from random import choice

from faker import Faker
from sqlmodel import Session
from typing_extensions import Unpack

from app.enums.gender_enum import GenderEnum
from app.factories.UserFactoryArguments import KwargsArguments
from app.models.user.user_table import User


class UserFactory:
    """
    A factory class for creating User instances with randomized data using Faker.
    This class provides methods for building and persisting User objects,
    either individually or in batches.
    """

    def __init__(self, session: Session | None = None):
        """
        Initializes the UserFactory with an optional database session.

        Args:
        - session: Optional SQLAlchemy Session instance. If provided, it will be used to
                   save User objects to the database. If not provided, some methods
                   will raise an error when attempting to persist objects.
        """
        self.session = session
        self.fake = Faker()

    def build(self, **kwargs: Unpack[KwargsArguments]) -> User:
        """
        Builds a User instance with randomized or provided data.

        This method creates a User object using Faker to generate random data for
        each attribute. If specific attribute values are provided via kwargs,
        those values will override the random values.

        Args:
        - kwargs: Optional keyword arguments for setting specific User attributes.

        Returns:
        - User: A User instance with the specified or randomized data.
        """
        from app.infrastructure.security import get_password_hash

        is_employed = kwargs.get("is_employed", self.fake.pybool())
        workplace = kwargs.get("workplace", self.fake.job())
        if not is_employed:
            workplace = ""

        return User(
            id=kwargs.get("id", uuid.uuid4()),
            email=kwargs.get("email", self.fake.email()),
            hashed_password=kwargs.get(
                "hashed_password", get_password_hash(self.fake.word())
            ),
            full_name=kwargs.get("full_name", self.fake.name()),
            is_active=kwargs.get("is_active", self.fake.pybool()),
            is_agreed=kwargs.get("is_agreed", self.fake.pybool()),
            is_studying=kwargs.get("is_studying", self.fake.pybool()),
            studyplace=kwargs.get("studyplace", self.fake.word()),
            age=kwargs.get("age", self.fake.pyint(18, 50)),
            gender=kwargs.get("gender", choice(list(GenderEnum))),
            is_employed=is_employed,
            workplace=workplace,
        )

    def create(self, **kwargs: Unpack[KwargsArguments]) -> User:
        """
        Builds and persists a User instance to the database.

        This method first builds a User object and then saves it to the database
        session if one is provided. If no session is provided, it raises a RuntimeError.

        Args:
        - kwargs: Optional keyword arguments for setting specific User attributes.

        Returns:
        - User: The persisted User instance.

        Raises:
        - RuntimeError: If no database session is provided.
        """
        user = self.build(**kwargs)

        if self.session is None:
            raise RuntimeError("No session provided.")

        roles = kwargs.get("roles", [])
        if roles:
            for role in roles:
                user.roles.append(role)

        self.session.add(user)
        self.session.commit()

        return user

    def build_batch(self, size: int, **kwargs: Unpack[KwargsArguments]) -> list[User]:
        """
        Builds a batch of User instances with randomized or provided data.

        This method creates a list of User objects using Faker to generate random data
        for each attribute. The number of User objects to create is specified by `size`.

        Args:
        - size: The number of User instances to build.
        - kwargs: Optional keyword arguments for setting specific User attributes.

        Returns:
        - list[User]: A list of User instances with the specified or randomized data.
        """
        return [self.build(**kwargs) for _ in range(size)]

    def create_batch(self, size: int, **kwargs: Unpack[KwargsArguments]) -> list[User]:
        """
        Builds and persists a batch of User instances to the database.

        This method creates a list of User objects and then saves them to the database
        session if one is provided. If no session is provided, it raises a RuntimeError.

        Args:
        - size: The number of User instances to create and persist.
        - kwargs: Optional keyword arguments for setting specific User attributes.

        Returns:
        - list[User]: A list of persisted User instances.

        Raises:
        - RuntimeError: If no database session is provided.
        """
        users = [self.build(**kwargs) for _ in range(size)]

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.bulk_save_objects(users)
        self.session.commit()

        return users
