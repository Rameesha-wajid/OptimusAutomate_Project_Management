from flask import Blueprint
from flask import request
from flask import redirect
from models import Activity
from flask import url_for
from flask import render_template
from datetime import datetime
from flask import jsonify
from flask_login import current_user

from models import Comment

from models import User
from flask_login import login_required

from extensions import db

from models import Card
from models import List


cards = Blueprint(
    "cards",
    __name__
)


# ===================================
# CREATE CARD
# ===================================

@cards.route(
    "/card/create/<int:list_id>",
    methods=["POST"]
)
@login_required
def create_card(list_id):

    title = request.form.get("title")

    if not title:
        return redirect(request.referrer)

    target_list = List.query.get_or_404(
        list_id
    )

    card_count = Card.query.filter_by(
        list_id=list_id
    ).count()

    card = Card(
        title=title,
        list_id=list_id,
        position=card_count
    )
    db.session.add(card)

    # Save the card first so it gets an ID
    db.session.commit()
    activity = Activity(
    action="Created the card",
    card_id=card.id,
    user_id=current_user.id
   )

    db.session.add(activity)
    db.session.commit()
    return redirect(
        url_for(
            "boards.board",
            board_id=target_list.board_id
        )
    )


# ===================================
# DELETE CARD
# ===================================

@cards.route(
    "/card/delete/<int:card_id>"
)
@login_required
def delete_card(card_id):

    card = Card.query.get_or_404(
        card_id
    )

    board_id = card.list.board_id

    # Delete activities first
    Activity.query.filter_by(card_id=card.id).delete()

    # Delete comments
    Comment.query.filter_by(card_id=card.id).delete()

    # Delete the card
    db.session.delete(card)

    db.session.commit()

    return redirect(
        url_for(
            "boards.board",
            board_id=board_id
        )
    )

# ===================================
# EDIT CARD
# ===================================

@cards.route("/card/edit/<int:card_id>", methods=["GET", "POST"])
@login_required
def edit_card(card_id):

    card = Card.query.get_or_404(card_id)

    users = User.query.order_by(User.username).all()

    if request.method == "POST":

        card.title = request.form.get("title")

        card.description = request.form.get("description")

        due_date = request.form.get("due_date")

        assigned_to = request.form.get("assigned_to")

        if due_date:
            card.due_date = datetime.strptime(
                due_date,
                "%Y-%m-%d"
            ).date()
        else:
            card.due_date = None

        if assigned_to:
            card.assigned_to = int(assigned_to)
        else:
            card.assigned_to = None
        
        activity = Activity(
        action="Updated card details",
        card_id=card.id,
        user_id=current_user.id
    )

        db.session.add(activity)
        db.session.commit()

        return redirect(
            url_for(
                "boards.board",
                board_id=card.list.board_id
        )
    )

    comments = Comment.query.filter_by(
    card_id=card.id
    ).order_by(Comment.created_at.desc()).all()

    return render_template(
    "edit_card.html",
    card=card,
    users=users,
    comments=comments
    )
# ===================================
# ADD COMMENT
# ===================================

@cards.route("/card/comment/<int:card_id>", methods=["POST"])
@login_required
def add_comment(card_id):

    card = Card.query.get_or_404(card_id)

    text = request.form.get("comment")

    if text:

        comment = Comment(

            text=text,

            card_id=card.id,

            user_id=current_user.id

        )

        db.session.add(comment)

        db.session.commit()
        activity = Activity(
        action="Added a comment",
        card_id=card.id,
        user_id=current_user.id
       )

        db.session.add(activity)
        db.session.commit()
    return redirect(

        url_for(

            "cards.edit_card",

            card_id=card.id

        )

    )
# ===================================
# MOVE CARD
# ===================================

@cards.route("/card/move", methods=["POST"])
@login_required
def move_card():

    data = request.get_json()

    card_id = data.get("card_id")
    list_id = data.get("list_id")
    position = data.get("position")

    card = Card.query.get_or_404(card_id)

    card.list_id = list_id
    card.position = position

    db.session.commit()

    return jsonify({
        "success": True
    })
# ===================================
# REORDER CARDS
# ===================================

@cards.route("/cards/reorder", methods=["POST"])
@login_required
def reorder_cards():

    data = request.get_json()

    list_id = data["list_id"]

    cards = data["cards"]

    for item in cards:

        card = Card.query.get(item["card_id"])

        if card:

            card.list_id = list_id

            card.position = item["position"]

    db.session.commit()

    return jsonify(success=True)