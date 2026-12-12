# TRÄNINGS TRACKER SYSTEM - Databasanslutning
#
# Inställningarna läses från miljövariabler, så att inget lösenord
# sparas i koden. Exempel:
#   export DB_PASSWORD=ditt_losenord      (Windows: set DB_PASSWORD=...)

import os

import mysql.connector


def get_connection():
    """Skapar och returnerar en anslutning till databasen."""
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "trainings_tracker"),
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
