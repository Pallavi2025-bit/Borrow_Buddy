from flask import Flask, request, jsonify
from db import get_db_connection

# Import blueprints from routes folder
from routes.ML_api import ml_bp
from routes.borrow_request import borrow_request_bp
from routes.auth import auth_bp, token_required
app = Flask(__name__)

# Registered ML blueprint
app.register_blueprint(ml_bp)
app.register_blueprint(auth_bp)

#Register Borrow Request Blueprint
app.register_blueprint(borrow_request_bp)

# Combined BorrowBuddy inventory
items = [

    # SPORTS ITEMS
    {"id": 1, "name": "Football", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 2, "name": "Badminton Racket", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 3, "name": "Shuttle", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 4, "name": "Chess Board", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 5, "name": "Chess pieces", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 6, "name": "Carrom Board", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 7, "name": "Carrom coins", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 8, "name": "Table Tennis", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 9, "name": "Tennis Ball", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 10, "name": "Volleyball", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 11, "name": "Cricket Bat", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 12, "name": "Skipping Rope", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 13, "name": "Basketball", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 14, "name": "Cricket Stumps", "category": "Sports","category_Id":101, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 15, "name": "Cricket Ball", "category": "Sports","category_Id":101, "type": "consumable", "condition": "Good", "availability": True},
 
    # ELECTRONICS GADGETS
    {"id": 1, "name": "Headphones", "category": "Electronics Gadgets","category_Id":201, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 2, "name": "Mouse", "category": "Electronics Gadgets","category_Id":201,"type": "borrowable", "condition": "Good", "availability": True},
    {"id": 3, "name": "Keyboard", "category": "Electronics Gadgets","category_Id":201, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 4, "name": "Laptop", "category": "Electronics Gadgets","category_Id":201, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 5, "name": "Charging Cable", "category": "Electronics Gadgets","category_Id":201, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 6, "name": "Charging Adapter", "category": "Electronics Gadgets","category_Id":201, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 7, "name": "Extension Cord", "category": "Electronics Gadgets","category_Id":201, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 8, "name": "Power Bank", "category": "Electronics Gadgets","category_Id":201, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 9, "name": " Wired Earphone", "category": "Electronics Gadgets", "category_Id":201,"type": "borrowable", "condition": "Good", "availability": True},
    {"id": 10, "name": "Wireless Earbud", "category": "Electronics Gadgets","category_Id":201, "type": "borrowable", "condition": "Good", "availability": True},

    # EGD INSTRUMENTS
    {"id": 1, "name": "Drawing Board", "category": "EGD Instruments","category_Id":301, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 2, "name": "Mini Drafter", "category": "EGD Instruments","category_Id":301, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 3, "name": "Compass", "category": "EGD Instruments","category_Id":301, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 4, "name": "Set Squares", "category": "EGD Instruments","category_Id":301, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 5, "name": "Drawing Scale", "category": "EGD Instruments","category_Id":301, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 6, "name": "Protractor", "category": "EGD Instruments","category_Id":301, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 7, "name": "Drawing Pencils", "category": "EGD Instruments","category_Id":301, "type": "consumable", "condition": "New", "availability": True},
    {"id": 8, "name": "Drawing Templates", "category": "EGD Instruments","category_Id":301, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 9, "name": "Eraser and Sharpener", "category": "EGD Instruments","category_Id":301, "type": "consumable", "condition": "New", "availability": True},
    {"id": 10, "name": "Instrument Box", "category": "EGD Instruments","category_Id":301, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 11, "name": "French Curve", "category": "EGD Instruments","category_Id":301, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 12, "name": "Drawing Sheets", "category": "EGD Instruments","category_Id":301, "type": "consumable", "condition": "New", "availability": True},

    # HEALTH & FIRST AID
    {"id": 1, "name": "Bandage", "category": "Health & First Aid","category_Id":401, "type": "consumable", "condition": "New", "availability": True},
    {"id": 2, "name": "Thermometer", "category": "Health & First Aid","category_Id":401, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 3, "name": "Gauze Dressing", "category": "Health & First Aid","category_Id":401, "type": "consumable", "condition": "New", "availability": True},
    {"id": 4, "name": "Cotton Roll", "category": "Health & First Aid","category_Id":401, "type": "consumable", "condition": "New", "availability": True},
    {"id": 5, "name": "Hot Water Bag", "category": "Health & First Aid","category_Id":401, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 6, "name": "Ice Pack", "category": "Health & First Aid","category_Id":401, "type": "borrowable", "condition": "Good", "availability": True},
    {"id": 7, "name": "Headache Balm", "category": "Health & First Aid","category_Id":401, "type": "pharmacy_only", "condition": "New", "availability": False},
    {"id": 8, "name": "Pain Relief Spray", "category": "Health & First Aid","category_Id":401, "type": "pharmacy_only", "condition": "New", "availability": False},
    {"id": 9, "name": "Fever Medicines", "category": "Health & First Aid","category_Id":401, "type": "pharmacy_only", "condition": "New", "availability": False},
    {"id": 10, "name": "Stomach Pain Medicines", "category": "Health & First Aid","category_Id":401, "type": "pharmacy_only", "condition": "New", "availability": False},
    {"id": 11, "name": "Headache Medicines", "category": "Health & First Aid","category_Id":401, "type": "pharmacy_only", "condition": "New", "availability": False},
    {"id": 12, "name": "Vomiting Medicines", "category": "Health & First Aid","category_Id":401, "type": "pharmacy_only", "condition": "New", "availability": False}
]


# HOME API
@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to BorrowBuddy API",
        "status": "success"
    })


# GET ALL ITEMS
# GET ALL ITEMS FROM DATABASE
@app.route("/items", methods=["GET"])
def get_items():

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
        SELECT
            i.item_id,
            i.category_item_id AS id,
            i.item_name AS name,
            i.category_id AS category_Id,
            c.category_name AS category,
            i.type,
            i.item_condition AS `condition`,
            i.availability
        FROM Items i
        LEFT JOIN Categories c
        ON i.category_id = c.category_id
        """

        cursor.execute(query)

        items = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify({
            "status": "success",
            "total_items": len(items),
            "items": items
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# GET ITEMS BY CATEGORY
# GET ITEMS BY CATEGORY FROM DATABASE
@app.route("/categories/<int:category_id>/items", methods=["GET"])
def get_items_by_category(category_id):

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
        SELECT
            i.item_id,
            i.category_item_id AS id,
            i.item_name AS name,
            i.category_id AS category_Id,
            c.category_name AS category,
            i.type,
            i.item_condition AS `condition`,
            i.availability
        FROM Items i
        LEFT JOIN Categories c
        ON i.category_id = c.category_id
        WHERE i.category_id = %s
        """

        cursor.execute(query, (category_id,))
        filtered_items = cursor.fetchall()

        cursor.close()
        connection.close()

        if not filtered_items:
            return jsonify({
                "status": "error",
                "message": "Category not found"
            }), 404

        return jsonify({
            "status": "success",
            "category_id": category_id,
            "total_items": len(filtered_items),
            "items": filtered_items
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# GET SINGLE ITEM BY ID
@app.route("/categories/<int:category_id>/items/<int:item_id>", methods=["GET"])
def get_item_by_id(category_id, item_id):

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
        SELECT
            i.item_id,
            i.category_item_id AS id,
            i.item_name AS name,
            i.category_id AS category_Id,
            c.category_name AS category,
            i.type,
            i.item_condition AS `condition`,
            i.availability
        FROM Items i
        LEFT JOIN Categories c
        ON i.category_id = c.category_id
        WHERE i.category_id = %s
        AND i.category_item_id = %s
        """

        cursor.execute(query, (category_id, item_id))
        item = cursor.fetchone()

        cursor.close()
        connection.close()

        if item:
            return jsonify({
                "status": "success",
                "item": item
            }), 200

        return jsonify({
            "status": "error",
            "message": "Item not found"
        }), 404

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500
    
# GET - SEARCH ITEMS BY NAME
# GET - SEARCH ITEMS BY NAME FROM DATABASE
@app.route("/items/search", methods=["GET"])
def search_items():

    search_name = request.args.get("name", "").strip()

    if not search_name:
        return jsonify({
            "status": "error",
            "message": "Search name is required"
        }), 400

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
        SELECT
            i.item_id,
            i.category_item_id AS id,
            i.item_name AS name,
            i.category_id AS category_Id,
            c.category_name AS category,
            i.type,
            i.item_condition AS `condition`,
            i.availability
        FROM Items i
        LEFT JOIN Categories c
        ON i.category_id = c.category_id
        WHERE LOWER(i.item_name) LIKE LOWER(%s)
        """

        cursor.execute(query, (f"%{search_name}%",))
        filtered_items = cursor.fetchall()

        cursor.close()
        connection.close()

        return jsonify({
            "status": "success",
            "total_items": len(filtered_items),
            "items": filtered_items
        }), 200

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# POST - ADD NEW ITEM
@app.route("/items", methods=["POST"])
@token_required
def add_item():
    data = request.get_json()

    # EMPTY REQUEST VALIDATION
    if not isinstance(data, dict) or not data:
        return jsonify({
            "status": "error",
            "message": "Request body must be a non-empty JSON object"
        }), 400

    # 1. REQUIRED FIELD VALIDATION
    required_fields = ["name", "category", "category_Id", "type", "condition"]

    for field in required_fields:
        if field not in data:
            return jsonify({
                "status": "error",
                "message": f"{field} is required"
            }), 400

    # 2. EXTRA FIELD VALIDATION
    allowed_fields = {
        "name",
        "category",
        "category_Id",
        "type",
        "condition",
        "availability"
    }

    extra_fields = set(data.keys()) - allowed_fields

    if extra_fields:
        return jsonify({
            "status": "error",
            "message": "Unexpected fields are not allowed",
            "fields": list(extra_fields)
        }), 400

    # 3. DATA TYPE VALIDATION
    if not isinstance(data["name"], str):
        return jsonify({"status": "error", "message": "Name must be a string"}), 400

    if not isinstance(data["category"], str):
        return jsonify({"status": "error", "message": "Category must be a string"}), 400

    if type(data["category_Id"]) is not int:
        return jsonify({"status": "error", "message": "Category ID must be an integer"}), 400

    if not isinstance(data["type"], str):
        return jsonify({"status": "error", "message": "Type must be a string"}), 400

    if not isinstance(data["condition"], str):
        return jsonify({"status": "error", "message": "Condition must be a string"}), 400

    if "availability" in data and type(data["availability"]) is not bool:
        return jsonify({"status": "error", "message": "Availability must be a boolean"}), 400

    # 4. EMPTY VALUE VALIDATION
    if not data["name"].strip():
        return jsonify({"status": "error", "message": "Item name cannot be empty"}), 400

    if not data["category"].strip():
        return jsonify({"status": "error", "message": "Category cannot be empty"}), 400

    if not data["type"].strip():
        return jsonify({"status": "error", "message": "Type cannot be empty"}), 400

    if not data["condition"].strip():
        return jsonify({"status": "error", "message": "Condition cannot be empty"}), 400

    category_id = data["category_Id"]

    # 5. CATEGORY VALIDATION
    category_mapping = {
        101: "Sports",
        201: "Electronics Gadgets",
        301: "EGD Instruments",
        401: "Health & First Aid"
    }

    if category_id not in category_mapping:
        return jsonify({
            "status": "error",
            "message": "Invalid category ID"
        }), 400

    if data["category"] != category_mapping[category_id]:
        return jsonify({
            "status": "error",
            "message": "Category name does not match category ID"
        }), 400

    # 6. TYPE VALIDATION
    valid_types = ["borrowable", "consumable", "pharmacy_only"]

    if data["type"] not in valid_types:
        return jsonify({
            "status": "error",
            "message": "Invalid item type"
        }), 400

    # 7. CONDITION VALIDATION
    valid_conditions = ["New", "Good", "Fair", "Poor"]

    if data["condition"] not in valid_conditions:
        return jsonify({
            "status": "error",
            "message": "Invalid item condition"
        }), 400

    # 8. PHARMACY BUSINESS RULE VALIDATION
    if data["type"] == "pharmacy_only":

        if category_id != 401:
            return jsonify({
                "status": "error",
                "message": "Pharmacy-only items are allowed only in Health & First Aid"
            }), 400

        if data.get("availability", True) is True:
            return jsonify({
                "status": "error",
                "message": "Pharmacy-only items cannot be available for borrowing"
            }), 400

    # 9. DUPLICATE ITEM VALIDATION
    # 9. DATABASE CONNECTION AND DUPLICATE VALIDATION
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        new_item_name = data["name"].strip()

        cursor.execute("""
            SELECT item_id
            FROM Items
            WHERE LOWER(TRIM(item_name)) = LOWER(TRIM(%s))
            AND category_id = %s
        """, (new_item_name, category_id))

        existing_item = cursor.fetchone()

        if existing_item:
            cursor.close()
            connection.close()

            return jsonify({
                "status": "error",
                "message": "Item already exists in this category"
            }), 409

        # 10. GENERATE CATEGORY ITEM ID
        cursor.execute("""
            SELECT COALESCE(MAX(category_item_id), 0) + 1 AS next_id
            FROM Items
            WHERE category_id = %s
        """, (category_id,))

        result = cursor.fetchone()
        new_category_item_id = result["next_id"]

        # 11. INSERT NEW ITEM INTO DATABASE
        availability = data.get("availability", True)
        user_id = request.user_id  # Get the user ID from the token

        cursor.execute("""
            INSERT INTO Items
            (user_id, item_name, category_id, type,
             item_condition, availability, category_item_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (
            user_id,
            new_item_name,
            category_id,
            data["type"],
            data["condition"],
            availability,
            new_category_item_id
        ))

        connection.commit()

        new_item = {
            "item_id": cursor.lastrowid,
            "id": new_category_item_id,
            "name": new_item_name,
            "category": data["category"],
            "category_Id": category_id,
            "type": data["type"],
            "condition": data["condition"],
            "availability": availability
        }

        cursor.close()
        connection.close()

        return jsonify({
            "status": "success",
            "message": "Item added successfully",
            "item": new_item
        }), 201

    except Exception as e:
        if 'connection' in locals() and connection.is_connected():
            connection.rollback()
            connection.close()

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

# PUT - UPDATE ITEM
@app.route("/categories/<int:category_id>/items/<int:item_id>", methods=["PUT"])
@token_required
def update_item(category_id, item_id):

    data = request.get_json()

    # EMPTY REQUEST VALIDATION
    if not data:
        return jsonify({
            "status": "error",
            "message": "Request body is required"
        }), 400

    # EXTRA FIELD VALIDATION
    allowed_fields = ["name", "type", "condition", "availability"]

    for field in data:
        if field not in allowed_fields:
            return jsonify({
                "status": "error",
                "message": f"Cannot update field: {field}"
            }), 400

    # DATA TYPE VALIDATION
    if "name" in data and not isinstance(data["name"], str):
        return jsonify({
            "status": "error",
            "message": "Name must be a string"
        }), 400

    if "type" in data and not isinstance(data["type"], str):
        return jsonify({
            "status": "error",
            "message": "Type must be a string"
        }), 400

    if "condition" in data and not isinstance(data["condition"], str):
        return jsonify({
            "status": "error",
            "message": "Condition must be a string"
        }), 400

    if "availability" in data and type(data["availability"]) is not bool:
        return jsonify({
            "status": "error",
            "message": "Availability must be a boolean"
        }), 400

    # EMPTY STRING VALIDATION
    for field in ["name", "type", "condition"]:
        if field in data and not data[field].strip():
            return jsonify({
                "status": "error",
                "message": f"{field} cannot be empty"
            }), 400

    # FIND AND UPDATE ITEM
    # FIND AND UPDATE ITEM IN DATABASE
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                i.item_id,
                i.category_item_id AS id,
                i.item_name AS name,
                i.category_id AS category_Id,
                c.category_name AS category,
                i.type,
                i.item_condition AS `condition`,
                i.availability
            FROM Items i
            LEFT JOIN Categories c
            ON i.category_id = c.category_id
            WHERE i.category_id = %s
            AND i.category_item_id = %s
            AND i.user_id = %s
        """, (category_id, item_id, request.user_id))

        item = cursor.fetchone()

        if not item:
            cursor.close()
            connection.close()

            return jsonify({
                "status": "error",
                "message": "Item not found"
            }), 404

        # UPDATE ONLY PROVIDED FIELDS
        update_fields = []
        values = []

        field_mapping = {
            "name": "item_name",
            "type": "type",
            "condition": "item_condition",
            "availability": "availability"
        }

        for field, value in data.items():
            update_fields.append(f"{field_mapping[field]} = %s")
            values.append(value.strip() if field == "name" else value)

        values.extend([category_id, item_id,request.user_id])  # Add category_id, item_id, and user_id to the values list

        query = f"""
           UPDATE Items
            SET {', '.join(update_fields)}
            WHERE category_id = %s
            AND category_item_id = %s
            AND user_id = %s
         """

        cursor.execute(query, tuple(values))
        connection.commit()

        # FETCH UPDATED ITEM
        cursor.execute("""
            SELECT
                i.item_id,
                i.category_item_id AS id,
                i.item_name AS name,
                i.category_id AS category_Id,
                c.category_name AS category,
                i.type,
                i.item_condition AS `condition`,
                i.availability
            FROM Items i
            LEFT JOIN Categories c
            ON i.category_id = c.category_id
            WHERE i.category_id = %s
            AND i.category_item_id = %s
        """, (category_id, item_id))

        updated_item = cursor.fetchone()

        cursor.close()
        connection.close()

        return jsonify({
            "status": "success",
            "message": "Item updated successfully",
            "item": updated_item
        }), 200

    except Exception as e:
        if 'connection' in locals() and connection.is_connected():
            connection.rollback()
            connection.close()

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

 # DELETE - REMOVE ITEM
@app.route("/categories/<int:category_id>/items/<int:item_id>", methods=["DELETE"])
@token_required
def delete_item(category_id, item_id):

    # DELETE ITEM FROM DATABASE
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM Items
            WHERE category_id = %s
            AND category_item_id = %s
            AND user_id = %s
        """, (category_id, item_id, request.user_id))
        
        if cursor.rowcount == 0:
            cursor.close()
            connection.close()

            return jsonify({
                "status": "error",
                "message": "Item not found"
            }), 404

        connection.commit()

        cursor.close()
        connection.close()

        return jsonify({
            "status": "success",
            "message": "Item deleted successfully"
        }), 200

    except Exception as e:
        if 'connection' in locals() and connection.is_connected():
            connection.rollback()
            connection.close()

        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route("/protected", methods=["GET"])
@token_required
def protected():
    return jsonify({
        "message": "Token verified successfully",
        "user_id": request.user_id
    }), 200

if __name__ == "__main__":
    app.run(debug=True)

