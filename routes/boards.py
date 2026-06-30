from enum import member

from models import Board, List, BoardMember
from flask import Blueprint, flash, render_template, request, redirect, url_for
from flask_login import login_required, current_user

from extensions import db
from models import Board, BoardMember, List, User

boards = Blueprint("boards", __name__)


@boards.route("/dashboard")
@login_required
def dashboard():

    all_boards = Board.query.filter_by(
        owner_id=current_user.id
    ).all()

    return render_template(
        "dashboard.html",
        boards=all_boards
    )


@boards.route("/board/create", methods=["POST"])
@login_required
def create_board():

    title = request.form.get("title")

    description = request.form.get("description")

    color = request.form.get("color")

    if title:

        board = Board(
            title=title,
            description=description,
            color=color,
            owner_id=current_user.id
        )

        db.session.add(board)

        db.session.commit()
        member = BoardMember(
            board_id=board.id,
            user_id=current_user.id
              )

        db.session.add(member)
        db.session.commit()

    return redirect(url_for("boards.dashboard"))


@boards.route("/board/<int:board_id>")
@login_required
def board(board_id):

    board = Board.query.get_or_404(board_id)

    lists = List.query.filter_by(
        board_id=board.id
    ).order_by(List.position).all()

    members = BoardMember.query.filter_by(
        board_id=board.id
    ).all()

    return render_template(
        "board.html",
        board=board,
        lists=lists,
        members=members
    )
@boards.route("/board/delete/<int:board_id>")
@login_required
def delete_board(board_id):

    board = Board.query.get_or_404(board_id)

    # Delete all board members first
    BoardMember.query.filter_by(board_id=board.id).delete()

    db.session.delete(board)

    db.session.commit()

    return redirect(url_for("boards.dashboard"))
@boards.route("/list/create/<int:board_id>", methods=["POST"])
@login_required
def create_list(board_id):

    title = request.form.get("title")

    count = List.query.filter_by(
        board_id=board_id
    ).count()

    new_list = List(
        title=title,
        board_id=board_id,
        position=count
    )

    db.session.add(new_list)

    db.session.commit()

    return redirect(
        url_for(
            "boards.board",
            board_id=board_id
        )
    )

@boards.route("/board/<int:board_id>/invite", methods=["POST"])
@login_required
def invite_member(board_id):

    board = Board.query.get_or_404(board_id)

    username = request.form.get("username")

    user = User.query.filter_by(username=username).first()

    if not user:

        flash("User not found.", "danger")
        return redirect(url_for("boards.board", board_id=board.id))

    exists = BoardMember.query.filter_by(
        board_id=board.id,
        user_id=user.id
    ).first()

    if exists:

        flash("User already added.", "warning")

    else:

        member = BoardMember(
            board_id=board.id,
            user_id=user.id
        )

        db.session.add(member)
        db.session.commit()

        flash("Member invited successfully!", "success")

    return redirect(
        url_for("boards.board", board_id=board.id)
    )