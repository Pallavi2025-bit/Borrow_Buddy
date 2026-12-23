
from flask import Blueprint, request, jsonify
from db import get_db_connection

borrow_request_bp = Blueprint('borrow_request', __name__)

# REQUIREMENT 1: GET AVAILABLE ITEms

@borrow_request_bp.route('/items/available', methods=['GET'])
def get_available_items():

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT
                item_id,
                item_name,
                description,
                user_id,
                category_id,
                type,
                item_condition,
                status,
                availability
            FROM Items
            WHERE status = 'Available'
            AND availability = TRUE
            AND type = 'borrowable'
            ORDER BY created_at DESC
        """

        cursor.execute(query)
        items = cursor.fetchall()

        return jsonify({
            "success": True,
            "total_items": len(items),
            "items": items
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to fetch available items"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# REQUIREMENT 2: SEND BORROW REQUEST

@borrow_request_bp.route('/borrow-requests', methods=['POST'])
def create_borrow_request():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Valid JSON request body is required"
        }), 400

    borrower_id = data.get('borrower_id')
    item_id = data.get('item_id')

    # Validate IDs
    if (
        isinstance(borrower_id, bool)
        or not isinstance(borrower_id, int)
        or borrower_id <= 0
        or isinstance(item_id, bool)
        or not isinstance(item_id, int)
        or item_id <= 0
    ):
        return jsonify({
            "success": False,
            "message": "borrower_id and item_id must be positive integers"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        conn.start_transaction()
        cursor = conn.cursor(dictionary=True)

        # 1. Lock item to prevent concurrent availability checks
        cursor.execute("""
            SELECT
                item_id,
                user_id,
                status,
                availability,
                type
            FROM Items
            WHERE item_id = %s
            FOR UPDATE
        """, (item_id,))

        item = cursor.fetchone()

        if not item:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Item not found"
            }), 404

        # 2. Check borrower existence
        cursor.execute("""
            SELECT user_id
            FROM Users
            WHERE user_id = %s
        """, (borrower_id,))

        borrower = cursor.fetchone()

        if not borrower:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Borrower does not exist"
            }), 404

        # 3. Prevent owner from requesting own item
        if item['user_id'] == borrower_id:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "You cannot borrow your own item"
            }), 400

        # 4. Check availability
        if (
            item['status'] != 'Available'
            or not item['availability']
            or item['type'] != 'borrowable'
        ):
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Item is not available for borrowing"
            }), 400

        # 5. Check duplicate pending request
        cursor.execute("""
            SELECT request_id
            FROM Borrow_Requests
            WHERE item_id = %s
            AND borrower_id = %s
            AND status = 'PENDING'
            LIMIT 1
        """, (item_id, borrower_id))

        existing_request = cursor.fetchone()

        if existing_request:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "You already have a pending request for this item"
            }), 409

        # 6. Create borrow request
        cursor.execute("""
            INSERT INTO Borrow_Requests
                (item_id, borrower_id, status)
            VALUES
                (%s, %s, 'PENDING')
        """, (item_id, borrower_id))

        new_request_id = cursor.lastrowid

        conn.commit()

        return jsonify({
            "success": True,
            "message": "Borrow request sent successfully",
            "request_id": new_request_id,
            "status": "PENDING"
        }), 201

    except Exception:
        if conn:
            conn.rollback()

        return jsonify({
            "success": False,
            "message": "Failed to send borrow request"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# REQUIREMENT 3: OWNER VIEWS RECEIVED REQUESTS

@borrow_request_bp.route(
    '/borrow-requests/received',
    methods=['GET']
)
def get_received_requests():

    owner_id = request.args.get('owner_id', type=int)

    if not owner_id or owner_id <= 0:
        return jsonify({
            "success": False,
            "message": "Valid owner_id is required"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                br.request_id,
                br.item_id,
                i.item_name,
                br.borrower_id,
                u.name AS borrower_name,
                br.status,
                br.request_date,
                br.borrow_date,
                br.return_date
            FROM Borrow_Requests br
            INNER JOIN Items i
                ON br.item_id = i.item_id
            INNER JOIN Users u
                ON br.borrower_id = u.user_id
            WHERE i.user_id = %s
            ORDER BY br.request_date DESC
        """, (owner_id,))

        requests = cursor.fetchall()

        return jsonify({
            "success": True,
            "total_requests": len(requests),
            "requests": requests
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to fetch received requests"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# REQUIREMENT 4: ACCEPT BORROW REQUEST

@borrow_request_bp.route(
    '/borrow-requests/<int:request_id>/accept',
    methods=['PUT']
)
def accept_borrow_request(request_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Valid JSON request body is required"
        }), 400

    owner_id = data.get('owner_id')

    if (
        isinstance(owner_id, bool)
        or not isinstance(owner_id, int)
        or owner_id <= 0
    ):
        return jsonify({
            "success": False,
            "message": "Valid owner_id is required"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        conn.start_transaction()
        cursor = conn.cursor(dictionary=True)

        # 1. Find which item belongs to this request
        cursor.execute("""
            SELECT item_id
            FROM Borrow_Requests
            WHERE request_id = %s
        """, (request_id,))

        initial_request = cursor.fetchone()

        if not initial_request:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Borrow request not found"
            }), 404

        item_id = initial_request['item_id']

        # 2. Lock item first.
        # All accept/reject operations for this item use this lock.
        cursor.execute("""
            SELECT
                item_id,
                user_id,
                status,
                availability
            FROM Items
            WHERE item_id = %s
            FOR UPDATE
        """, (item_id,))

        item = cursor.fetchone()

        if not item:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Item not found"
            }), 404

        # 3. Verify owner
        if item['user_id'] != owner_id:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "You are not the owner of this item"
            }), 403

        # 4. Lock and retrieve request
        cursor.execute("""
            SELECT request_id, item_id, status
            FROM Borrow_Requests
            WHERE request_id = %s
            FOR UPDATE
        """, (request_id,))

        borrow_request = cursor.fetchone()

        if not borrow_request:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Borrow request not found"
            }), 404

        if borrow_request['status'] != 'PENDING':
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Only pending requests can be accepted"
            }), 400

        # 5. Check item availability
        if (
            item['status'] != 'Available'
            or not item['availability']
        ):
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Item is no longer available"
            }), 409

        # 6. Accept selected request
        cursor.execute("""
            UPDATE Borrow_Requests
            SET status = 'ACCEPTED'
            WHERE request_id = %s
        """, (request_id,))

        # 7. Reject all other pending requests for the same item
        cursor.execute("""
            UPDATE Borrow_Requests
            SET status = 'REJECTED'
            WHERE item_id = %s
            AND request_id != %s
            AND status = 'PENDING'
        """, (item_id, request_id))

        rejected_count = cursor.rowcount

        # 8. Update item status
        cursor.execute("""
            UPDATE Items
            SET status = 'Borrowed',
                availability = FALSE
            WHERE item_id = %s
        """, (item_id,))

        conn.commit()

        return jsonify({
            "success": True,
            "message": "Borrow request accepted successfully",
            "request_id": request_id,
            "status": "ACCEPTED",
            "item_status": "Borrowed",
            "availability": False,
            "other_requests_rejected": rejected_count
        }), 200

    except Exception:
        if conn:
            conn.rollback()

        return jsonify({
            "success": False,
            "message": "Failed to accept borrow request"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# REQUIREMENT 5: REJECT BORROW REQUEST

@borrow_request_bp.route(
    '/borrow-requests/<int:request_id>/reject',
    methods=['PUT']
)
def reject_borrow_request(request_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Valid JSON request body is required"
        }), 400

    owner_id = data.get('owner_id')

    if (
        isinstance(owner_id, bool)
        or not isinstance(owner_id, int)
        or owner_id <= 0
    ):
        return jsonify({
            "success": False,
            "message": "Valid owner_id is required"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        conn.start_transaction()
        cursor = conn.cursor(dictionary=True)

        # 1. Find item ID for this request
        cursor.execute("""
            SELECT item_id
            FROM Borrow_Requests
            WHERE request_id = %s
        """, (request_id,))

        initial_request = cursor.fetchone()

        if not initial_request:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Borrow request not found"
            }), 404

        item_id = initial_request['item_id']

        # 2. Lock item first
        cursor.execute("""
            SELECT user_id
            FROM Items
            WHERE item_id = %s
            FOR UPDATE
        """, (item_id,))

        item = cursor.fetchone()

        if not item:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Item not found"
            }), 404

        # 3. Verify owner
        if item['user_id'] != owner_id:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "You are not the owner of this item"
            }), 403

        # 4. Lock request
        cursor.execute("""
            SELECT request_id, status
            FROM Borrow_Requests
            WHERE request_id = %s
            FOR UPDATE
        """, (request_id,))

        borrow_request = cursor.fetchone()

        if not borrow_request:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Borrow request not found"
            }), 404

        if borrow_request['status'] != 'PENDING':
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "Only pending requests can be rejected"
            }), 400

        # 5. Reject request
        cursor.execute("""
            UPDATE Borrow_Requests
            SET status = 'REJECTED'
            WHERE request_id = %s
        """, (request_id,))

        conn.commit()

        return jsonify({
            "success": True,
            "message": "Borrow request rejected successfully",
            "request_id": request_id,
            "status": "REJECTED"
        }), 200

    except Exception:
        if conn:
            conn.rollback()

        return jsonify({
            "success": False,
            "message": "Failed to reject borrow request"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# REQUIREMENT 6: BORROWER VIEWS SENT REQUESTS / STATUS

@borrow_request_bp.route(
    '/borrow-requests/sent',
    methods=['GET']
)
def get_sent_requests():

    borrower_id = request.args.get('borrower_id', type=int)

    if not borrower_id or borrower_id <= 0:
        return jsonify({
            "success": False,
            "message": "Valid borrower_id is required"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                br.request_id,
                br.item_id,
                i.item_name,
                i.user_id AS owner_id,
                u.name AS owner_name,
                br.status,
                br.request_date,
                br.borrow_date,
                br.return_date
            FROM Borrow_Requests br
            INNER JOIN Items i
                ON br.item_id = i.item_id
            INNER JOIN Users u
                ON i.user_id = u.user_id
            WHERE br.borrower_id = %s
            ORDER BY br.request_date DESC
        """, (borrower_id,))

        requests = cursor.fetchall()

        return jsonify({
            "success": True,
            "total_requests": len(requests),
            "requests": requests
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "message": "Unable to fetch sent requests"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
