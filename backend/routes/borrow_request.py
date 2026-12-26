from flask import Blueprint, request, jsonify
from db import get_db_connection
from routes.auth import token_required
from datetime import datetime

borrow_request_bp = Blueprint('borrow_request', __name__)


# =====================================================
# REQUIREMENT 1: GET AVAILABLE ITEMS
# =====================================================

# CHANGE: This API is public.
# Users can browse available items without logging in.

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


# =====================================================
# REQUIREMENT 2: SEND BORROW REQUEST
# =====================================================

# CHANGE 1: Added @token_required.
# Only logged-in users can send borrow requests.
#
# CHANGE 2: borrower_id is obtained from request.user_id.
# We do NOT accept borrower_id from JSON.
# This prevents users from sending requests using
# another person's account ID.

@borrow_request_bp.route('/borrow-requests', methods=['POST'])
@token_required
def create_borrow_request():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Valid JSON request body is required"
        }), 400

    borrower_id = request.user_id
    item_id = data.get('item_id')

    # Validate item_id.
    # bool is checked separately because bool is a subclass of int.

    if (
        isinstance(item_id, bool)
        or not isinstance(item_id, int)
        or item_id <= 0
    ):
        return jsonify({
            "success": False,
            "message": "item_id must be a positive integer"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_db_connection()

        # Start transaction to keep database operations consistent.
        conn.start_transaction()

        cursor = conn.cursor(dictionary=True)

        # 1. Lock item to prevent concurrent borrowing operations.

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

        # 2. Check whether borrower exists.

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

        # 3. Prevent users from borrowing their own items.

        if item['user_id'] == borrower_id:
            conn.rollback()

            return jsonify({
                "success": False,
                "message": "You cannot borrow your own item"
            }), 400

        # 4. Check item availability and type.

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

        # 5. Prevent duplicate pending requests
        # from the same borrower for the same item.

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

        # 6. Insert new borrow request.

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


# =====================================================
# REQUIREMENT 3: OWNER VIEWS RECEIVED REQUESTS
# =====================================================

# CHANGE 1: Added @token_required.
# CHANGE 2: Removed owner_id from URL query parameters.
# CHANGE 3: Owner identity comes from the verified JWT token.
#
# A user cannot view another owner's received requests.

@borrow_request_bp.route(
    '/borrow-requests/received',
    methods=['GET']
)
@token_required
def get_received_requests():

    owner_id = request.user_id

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


# =====================================================
# REQUIREMENT 4: ACCEPT BORROW REQUEST
# =====================================================

# CHANGE 1: Added @token_required.
# CHANGE 2: Removed owner_id from JSON body.
# CHANGE 3: Owner identity comes from request.user_id.
#
# Only the actual item owner can accept a request.
#
# The item is locked during acceptance to prevent
# two pending requests from being accepted together.

@borrow_request_bp.route(
    '/borrow-requests/<int:request_id>/accept',
    methods=['PUT']
)
@token_required
def accept_borrow_request(request_id):

    owner_id = int(request.user_id)

    if request_id <= 0:
        return jsonify({
            "success": False,
            "message": "Invalid request ID"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        conn.start_transaction()
        cursor = conn.cursor(dictionary=True)

        # 1. Find the item associated with this request.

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

        # 2. Lock the item first.
        # This serializes accept/reject operations for the same item.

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

        # 3. Verify that the logged-in user owns the item.
        print("DEBUG OWNER ID:", repr(owner_id), type(owner_id))
        print("DEBUG ITEM OWNER ID:", repr(item['user_id']), type(item['user_id']))
        print("DEBUG ITEM ID:", item_id)

        if item['user_id'] != owner_id:
            conn.rollback()

            return jsonify({
                "success": False,
                "message": "You are not the owner of this item"
            }), 403

        # 4. Lock and retrieve the borrow request.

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

        # 5. Check whether item is still available.

        if (
            item['status'] != 'Available'
            or not item['availability']
            or item['type'] != 'borrowable'
        ):
            conn.rollback()

            return jsonify({
                "success": False,
                "message": "Item is no longer available"
            }), 409

        # 6. Accept the selected request.
        # borrow_date is recorded when the owner accepts.

        cursor.execute("""
            UPDATE Borrow_Requests
            SET status = 'ACCEPTED',
                borrow_date = CURDATE()
            WHERE request_id = %s
            AND status = 'PENDING'
        """, (request_id,))

        if cursor.rowcount != 1:
            conn.rollback()

            return jsonify({
                "success": False,
                "message": "Request could not be accepted"
            }), 409

        # 7. Reject all other pending requests for this item.

        cursor.execute("""
            UPDATE Borrow_Requests
            SET status = 'REJECTED'
            WHERE item_id = %s
            AND request_id != %s
            AND status = 'PENDING'
        """, (item_id, request_id))

        rejected_count = cursor.rowcount

        # 8. Update item status and availability.
        # This prevents another borrower from requesting it.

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
            "borrow_date": str(datetime.now().date()),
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


# =====================================================
# REQUIREMENT 5: REJECT BORROW REQUEST
# =====================================================

# CHANGE 1: Added @token_required.
# CHANGE 2: Removed owner_id from JSON body.
# CHANGE 3: Owner identity comes from the verified JWT token.
#
# Only the actual item owner can reject a request.
# Rejecting a request does not change item availability.

@borrow_request_bp.route(
    '/borrow-requests/<int:request_id>/reject',
    methods=['PUT']
)
@token_required
def reject_borrow_request(request_id):

    owner_id = int(request.user_id)

    if request_id <= 0:
        return jsonify({
            "success": False,
            "message": "Invalid request ID"
        }), 400

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        conn.start_transaction()
        cursor = conn.cursor(dictionary=True)

        # 1. Find the item ID for this request.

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

        # 2. Lock the item first to maintain consistent
        # lock order with the accept API.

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

        # 3. Verify the logged-in user is the item owner.

        if item['user_id'] != owner_id:
            conn.rollback()

            return jsonify({
                "success": False,
                "message": "You are not the owner of this item"
            }), 403

        # 4. Lock the request.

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

        # 5. Reject the selected request.

        cursor.execute("""
            UPDATE Borrow_Requests
            SET status = 'REJECTED'
            WHERE request_id = %s
            AND status = 'PENDING'
        """, (request_id,))

        if cursor.rowcount != 1:
            conn.rollback()

            return jsonify({
                "success": False,
                "message": "Request could not be rejected"
            }), 409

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


# =====================================================
# REQUIREMENT 6: BORROWER VIEWS SENT REQUESTS
# =====================================================

# CHANGE 1: Added @token_required.
# CHANGE 2: Removed borrower_id from URL query parameters.
# CHANGE 3: Borrower identity comes from request.user_id.
#
# A user can only see their own sent borrow requests.

@borrow_request_bp.route(
    '/borrow-requests/sent',
    methods=['GET']
)
@token_required
def get_sent_requests():

    borrower_id = request.user_id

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


# =====================================================
# PHASE 8: RETURN MANAGEMENT
# =====================================================

# REQUIREMENT 1: BORROWER SENDS RETURN REQUEST
# Only the borrower who has an ACCEPTED request
# can request to return the item.

@borrow_request_bp.route(
    '/borrow-requests/<int:request_id>/return',
    methods=['POST']
)
@token_required
def request_item_return(request_id):

    borrower_id = int(request.user_id)

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT request_id, borrower_id, status
            FROM Borrow_Requests
            WHERE request_id = %s
        """, (request_id,))

        borrow_request = cursor.fetchone()

        if not borrow_request:
            return jsonify({
                "success": False,
                "message": "Borrow request not found"
            }), 404

        # Verify borrower identity
        if int(borrow_request['borrower_id']) != borrower_id:
            return jsonify({
                "success": False,
                "message": "You are not the borrower"
            }), 403

        if borrow_request['status'] != 'ACCEPTED':
            return jsonify({
                "success": False,
                "message": "Only accepted requests can be returned"
            }), 400

        # Mark return request as RETURN_REQUESTED
        cursor.execute("""
            UPDATE Borrow_Requests
            SET status = 'RETURN_REQUESTED'
            WHERE request_id = %s
        """, (request_id,))

        conn.commit()

        return jsonify({
            "success": True,
            "message": "Return request sent successfully",
            "request_id": request_id,
            "status": "RETURN_REQUESTED"
        }), 200

    except Exception:
        if conn:
            conn.rollback()

        return jsonify({
            "success": False,
            "message": "Failed to send return request"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


# REQUIREMENT 2: OWNER CONFIRMS ITEM RETURN
# Only the actual item owner can confirm the return.
# Item becomes Available after confirmation.

@borrow_request_bp.route(
    '/borrow-requests/<int:request_id>/confirm-return',
    methods=['PUT']
)
@token_required
def confirm_item_return(request_id):

    owner_id = int(request.user_id)

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        conn.start_transaction()
        cursor = conn.cursor(dictionary=True)

        # Find item linked to borrow request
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

        # Lock item
        cursor.execute("""
            SELECT item_id, user_id, status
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

        # Verify owner
        if int(item['user_id']) != owner_id:
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "You are not the owner of this item"
            }), 403

        # Lock borrow request
        cursor.execute("""
            SELECT request_id, status
            FROM Borrow_Requests
            WHERE request_id = %s
            FOR UPDATE
        """, (request_id,))

        borrow_request = cursor.fetchone()

        if borrow_request['status'] != 'RETURN_REQUESTED':
            conn.rollback()
            return jsonify({
                "success": False,
                "message": "No pending return request found"
            }), 400

        # Update return details
        cursor.execute("""
            UPDATE Borrow_Requests
            SET status = 'RETURNED',
                actual_return_date = CURDATE()
            WHERE request_id = %s
        """, (request_id,))

        # Make item available again
        cursor.execute("""
            UPDATE Items
            SET status = 'Available',
                availability = TRUE
            WHERE item_id = %s
        """, (item_id,))

        conn.commit()

        return jsonify({
            "success": True,
            "message": "Item returned successfully",
            "request_id": request_id,
            "status": "RETURNED",
            "actual_return_date": str(datetime.now().date()),
            "item_status": "Available",
            "availability": True
        }), 200

    except Exception:
        if conn:
            conn.rollback()

        return jsonify({
            "success": False,
            "message": "Failed to confirm item return"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()



