from flask import Flask, request, jsonify
app=Flask(__name__)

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
@app.route("/items", methods=["GET"])
def get_items():
    return jsonify({
        "status": "success",
        "total_items": len(items),
        "items": items
    }), 200


# GET ITEMS BY CATEGORY
@app.route("/categories/<int:category_id>/items", methods=["GET"])
def get_items_by_category(category_id):

    filtered_items = [
        item for item in items
        if item["category_Id"] == category_id
    ]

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


# GET SINGLE ITEM BY ID
@app.route("/categories/<int:category_id>/items/<int:item_id>", methods=["GET"])
def get_item_by_id(category_id, item_id):

    for item in items:
        if item["category_Id"] == category_id and item["id"] == item_id:
            return jsonify({
                "status": "success",
                "item": item
            }), 200

    return jsonify({
        "status": "error",
        "message": "Item not found"
    }), 404

# GET - SEARCH ITEMS BY NAME
@app.route("/items/search", methods=["GET"])
def search_items():

    search_name = request.args.get("name", "").strip().casefold()

    if not search_name:
        return jsonify({
            "status": "error",
            "message": "Search name is required"
        }), 400

    filtered_items = [
        item for item in items
        if search_name in item["name"].strip().casefold()
    ]

    return jsonify({
        "status": "success",
        "total_items": len(filtered_items),
        "items": filtered_items
    }), 200


# POST - ADD NEW ITEM
@app.route("/items", methods=["POST"])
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
    new_item_name = data["name"].strip().casefold()

    for item in items:
        existing_item_name = item["name"].strip().casefold()

        if (
            existing_item_name == new_item_name
            and item["category_Id"] == category_id
        ):
            return jsonify({
                "status": "error",
                "message": "Item already exists in this category"
            }), 409

    # 10. CREATE NEW ITEM
    existing_ids = [
        item["id"] for item in items
        if item["category_Id"] == category_id
    ]

    new_item = {
        "id": max(existing_ids, default=0) + 1,
        "name": data["name"].strip(),
        "category": data["category"],
        "category_Id": category_id,
        "type": data["type"],
        "condition": data["condition"],
        "availability": data.get("availability", True)
    }

    # 11. ADD ITEM
    items.append(new_item)

    return jsonify({
        "status": "success",
        "message": "Item added successfully",
        "item": new_item
    }), 201

# PUT - UPDATE ITEM
@app.route("/categories/<int:category_id>/items/<int:item_id>", methods=["PUT"])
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
    for item in items:
        if item["category_Id"] == category_id and item["id"] == item_id:

            for field in data:
                item[field] = data[field]

            return jsonify({
                "status": "success",
                "message": "Item updated successfully",
                "item": item
            }), 200

    # ITEM NOT FOUND
    return jsonify({
        "status": "error",
        "message": "Item not found"
    }), 404

 # DELETE - REMOVE ITEM
@app.route("/categories/<int:category_id>/items/<int:item_id>", methods=["DELETE"])
def delete_item(category_id, item_id):

    for item in items:
        if item["category_Id"] == category_id and item["id"] == item_id:

            items.remove(item)

            return jsonify({
                "status": "success",
                "message": "Item deleted successfully"
            }), 200

    return jsonify({
        "status": "error",
        "message": "Item not found"
    }), 404


if __name__ == "__main__":
    app.run(debug=True)

