from flask import Blueprint, jsonify

from ML.recommendation import (
    get_available_items,
    encode_categories,
    calculate_similarity,
    recommend_items
)

ml_bp = Blueprint("ML", __name__)


@ml_bp.route("/recommend/<int:item_id>", methods=["GET"])
def get_recommendations(item_id):

    items = get_available_items()

    if not items:
        return jsonify({
            "message": "No available items found",
            "recommendations": []
        }), 200

    encoded_data = encode_categories(items)

    similarity_matrix = calculate_similarity(encoded_data)

    recommendations = recommend_items(
        item_id,
        items,
        similarity_matrix
    )

    return jsonify({
        "item_id": item_id,
        "recommendations": recommendations
    }), 200