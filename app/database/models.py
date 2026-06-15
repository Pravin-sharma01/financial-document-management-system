from sqlalchemy import *
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(100))
    email = Column(String(255), unique=True)
    password = Column(String(255))


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True)


class UserRole(Base):
    __tablename__ = "user_roles"

    id = Column(Integer, primary_key=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )

    role_id = Column(
        Integer,
        ForeignKey("roles.id")
    )


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True)

    title = Column(String(255))

    company_name = Column(String(255))

    document_type = Column(String(50))

    file_path = Column(Text)

    uploaded_by = Column(Integer)

    created_at = Column(DateTime)