
from config import get_db_connection


def test_database_connection():

    connection = None

    try:
        connection = get_db_connection()

        print("\n================================")
        print("DATABASE CONNECTION SUCCESSFUL")
        print("================================")

        with connection.cursor() as cursor:

            # Check database name
            cursor.execute("SELECT current_database();")
            database = cursor.fetchone()

            print("Database:", database["current_database"])

            # Check PostgreSQL version
            cursor.execute("SELECT version();")
            version = cursor.fetchone()

            print("PostgreSQL:", version["version"].split(",")[0])

            # Count database tables
            cursor.execute("""
                SELECT COUNT(*) AS total_tables
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_type = 'BASE TABLE';
            """)

            result = cursor.fetchone()

            print("Total Tables:", result["total_tables"])

            # Display table names
            cursor.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_type = 'BASE TABLE'
                ORDER BY table_name;
            """)

            tables = cursor.fetchall()

            print("\nDatabase Tables:")

            for table in tables:
                print("-", table["table_name"])

        print("\nDatabase Test Completed Successfully!")

    except Exception as error:
        print("\nDATABASE CONNECTION FAILED!")
        print("Error:", error)

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    test_database_connection()
