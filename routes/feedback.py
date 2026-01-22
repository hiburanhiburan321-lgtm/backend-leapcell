from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.feedback import Feedback
from models.user import User
from services.sentiment_service import analyzer

feedback = Blueprint('feedback', __name__)

def is_admin(user_id):
    user = User.query.get(user_id)
    return user and user.role == 'admin'

@feedback.route('', methods=['POST', 'OPTIONS'])
@jwt_required()
def submit_feedback():
    if request.method == 'OPTIONS':
        return '', 200

    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    rating = data.get('rating')
    feedback_type = data.get('feedback_type')
    comment = data.get('comment', '')

    if not rating or not feedback_type:
        return jsonify({"message": "Rating and feedback type are required"}), 400

    if rating < 1 or rating > 5:
        return jsonify({"message": "Rating must be between 1 and 5"}), 400

    sentiment_result = "Netral"
    if comment.strip():
        try:
            sentiment_result = analyzer.predict(comment)
        except Exception as e:
            print(f"\n!!! ERROR SENTIMEN: {str(e)} !!!\n")

            sentiment_result = "Error"

    fb = Feedback(
        user_id=user_id, # type: ignore
        rating=rating, # type: ignore
        feedback_type=feedback_type, # type: ignore
        comment=comment, # type: ignore
        sentiment=sentiment_result # type: ignore
    )

    db.session.add(fb)
    db.session.commit()

    return jsonify({
        "message": "Feedback submitted successfully",
        "sentiment_detected": sentiment_result
    }), 201

@feedback.route('/list', methods=['GET', 'OPTIONS'])
@jwt_required()
def list_feedback():
    if request.method == 'OPTIONS':
        return '', 200

    admin_id = int(get_jwt_identity())
    if not is_admin(admin_id):
        return jsonify({"message": "Admin only"}), 403

    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).all()

    return jsonify([
        {
            "id": f.id,
            "user_id": f.user_id,
            "rating": f.rating,
            "type": f.feedback_type,
            "comment": f.comment,
            "sentiment": f.sentiment,
            "date": f.created_at.strftime("%Y-%m-%d %H:%M")
        } for f in feedbacks
    ]), 200

@feedback.route('/<int:id>', methods=['PUT', 'OPTIONS'])
@jwt_required()
def update_feedback(id):
    if request.method == 'OPTIONS':
        return '', 200

    admin_id = int(get_jwt_identity())
    if not is_admin(admin_id):
        return jsonify({"message": "Admin only"}), 403

    fb = Feedback.query.get_or_404(id)
    data = request.get_json() or {}

    fb.rating = data.get('rating', fb.rating)
    fb.feedback_type = data.get('feedback_type', fb.feedback_type)
    fb.comment = data.get('comment', fb.comment)
    
    if 'comment' in data and data['comment'].strip():
        try:
            fb.sentiment = analyzer.predict(data['comment'])
        except:
            pass

    db.session.commit()
    return jsonify({"message": "Feedback updated"}), 200

@feedback.route('/<int:id>', methods=['DELETE', 'OPTIONS'])
@jwt_required()
def delete_feedback(id):
    if request.method == 'OPTIONS':
        return '', 200

    admin_id = int(get_jwt_identity())
    if not is_admin(admin_id):
        return jsonify({"message": "Admin only"}), 403

    fb = Feedback.query.get_or_404(id)
    db.session.delete(fb)
    db.session.commit()

    return jsonify({"message": "Feedback deleted"}), 200