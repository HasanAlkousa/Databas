# TRÄNINGS TRACKER SYSTEM - Databasanslutning

import mysql.connector

def get_connection():
    """Skapar och returnerar en anslutning till databasen."""
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="MyBoyHasan06",
        database="trainings_tracker"
    )
    return connection


def test_connection():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DATABASE()")
        result = cursor.fetchone()
        print(f"Ansluten till: {result[0]}")
        cursor.close()
        conn.close()
        return True
    except mysql.connector.Error as err:
        print(f"Fel: {err}")
        return False


if __name__ == "__main__":
    test_connection()