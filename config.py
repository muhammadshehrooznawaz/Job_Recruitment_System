
import os
import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

def get_db_connection():

    connection = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        row_factory=dict_row
    )

    return connection


from config import get_db_connection

try:
    connection = get_db_connection()

    print("PostgreSQL Connected Successfully!")

    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database();")
        result = cursor.fetchone()

        print("Database Name:", result["current_database"])

    connection.close()

except Exception as error:
    print("Connection Failed!")
    print(error)

