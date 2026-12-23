from db import get_db_connection

try:
    connection = get_db_connection()

    if connection.is_connected():
        print("MySQL Connected Successfully!")

        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")

        result = cursor.fetchone()
        print("Connected Database:", result[0])

        cursor.close()
        connection.close()

except Exception as e:
    print("Connection Failed:", e)
