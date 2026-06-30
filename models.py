from datetime import datetime, timedelta

from flask_login import UserMixin

from extensions import db


# ==========================================
# Board Members
# ==========================================

class BoardMember(db.Model):

    __tablename__ = "board_members"

    id = db.Column(db.Integer, primary_key=True)

    board_id = db.Column(
        db.Integer,
        db.ForeignKey("boards.id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    board = db.relationship(
        "Board",
        backref="members"
    )

    user = db.relationship(
        "User"
    )


# ==========================================
# Users
# ==========================================

class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    boards = db.relationship(
        "Board",
        backref="owner",
        lazy=True,
        cascade="all, delete"
    )

    comments = db.relationship(
        "Comment",
        backref="author",
        lazy=True,
        cascade="all, delete"
    )


# ==========================================
# Boards
# ==========================================

class Board(db.Model):
    __tablename__ = "boards"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.String(300)
    )

    color = db.Column(
        db.String(20),
        default="#0079bf"
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.utcnow() + timedelta(hours=5)
    )

    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    lists = db.relationship(
        "List",
        backref="board",
        lazy=True,
        cascade="all, delete"
    )

# ==========================================
# Lists
# ==========================================

class List(db.Model):
    __tablename__ = "lists"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(
        db.String(100),
        nullable=False
    )

    position = db.Column(
        db.Integer,
        default=0
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.utcnow() + timedelta(hours=5)
    )

    board_id = db.Column(
        db.Integer,
        db.ForeignKey("boards.id"),
        nullable=False
    )

    cards = db.relationship(
        "Card",
        backref="list",
        lazy=True,
        cascade="all, delete",
        order_by="Card.position"
    )


# ==========================================
# Cards
# ==========================================

class Card(db.Model):
    __tablename__ = "cards"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(
        db.String(200),
        nullable=False
    )

    description = db.Column(
        db.Text,
        default=""
    )

    due_date = db.Column(
        db.Date
    )

    position = db.Column(
        db.Integer,
        default=0
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.utcnow() + timedelta(hours=5)
    )

    assigned_to = db.Column(
        db.Integer,
        db.ForeignKey("users.id")
    )
    assigned_user = db.relationship(
        "User",
        foreign_keys=[assigned_to]
   ) 

    list_id = db.Column(
        db.Integer,
        db.ForeignKey("lists.id"),
        nullable=False
    )

    comments = db.relationship(
        "Comment",
        backref="card",
        lazy=True,
        cascade="all, delete"
    )


# ==========================================
# Comments
# ==========================================

class Comment(db.Model):
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)

    text = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
       default=lambda: datetime.utcnow() + timedelta(hours=5)
    )

    card_id = db.Column(
        db.Integer,
        db.ForeignKey("cards.id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )


class Activity(db.Model):

    __tablename__ = "activities"

    id = db.Column(db.Integer, primary_key=True)

    action = db.Column(db.String(255), nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.utcnow() + timedelta(hours=5)
    )

    card_id = db.Column(
        db.Integer,
        db.ForeignKey("cards.id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    card = db.relationship(
        "Card",
        backref="activities"
    )

    user = db.relationship(
        "User"
    )