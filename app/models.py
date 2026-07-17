from sqlalchemy import Column, Integer, String, Text, ForeignKey
from .database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    version = Column(Integer, nullable=False)


class Node(Base):
    __tablename__ = "nodes"

    id = Column(Integer, primary_key=True, index=True)

    document_id = Column(Integer, ForeignKey("documents.id"))

    heading = Column(String)
    level = Column(Integer)

    body = Column(Text)

    parent_id = Column(Integer, nullable=True)

    content_hash = Column(String)

    changed = Column(String, default="No")


class Selection(Base):
    __tablename__ = "selections"

    id = Column(Integer, primary_key=True)

    name = Column(String)

    version = Column(Integer)

    node_ids = Column(Text)