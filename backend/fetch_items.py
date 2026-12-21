from db import get_db_connection

def fetch_items():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT
        i.item_id,
        i.item_name,
        c.category_name,
        i.availability
    FROM items i
    LEFT JOIN categories c
    ON i.category_id = c.category_id
    """

    cursor.execute(query)
    items = cursor.fetchall()

    cursor.close()
    connection.close()

    return items


if __name__ == "__main__":
    items = fetch_items()

    print("Total Items Fetched:", len(items))

    for item in items:
        print(item)