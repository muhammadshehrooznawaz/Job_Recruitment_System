
from config import get_db_connection


def inspect_database():

    connection = None

    try:
        connection = get_db_connection()

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    table_name,
                    column_name,
                    data_type,
                    is_nullable
                FROM information_schema.columns
                WHERE table_schema = 'public'
                ORDER BY table_name, ordinal_position;
            """)

            columns = cursor.fetchall()

            current_table = None

            print("\n========== DATABASE STRUCTURE ==========\n")

            for column in columns:

                if current_table != column["table_name"]:
                    current_table = column["table_name"]

                    print(f"\nTABLE: {current_table}")
                    print("-" * 50)

                print(
                    f'{column["column_name"]} '
                    f'| {column["data_type"]} '
                    f'| Nullable: {column["is_nullable"]}'
                )

            cursor.execute("""
                SELECT
                    tc.table_name,
                    kcu.column_name,
                    ccu.table_name AS foreign_table,
                    ccu.column_name AS foreign_column
                FROM information_schema.table_constraints AS tc
                JOIN information_schema.key_column_usage AS kcu
                    ON tc.constraint_name = kcu.constraint_name
                    AND tc.constraint_schema = kcu.constraint_schema
                JOIN information_schema.constraint_column_usage AS ccu
                    ON ccu.constraint_name = tc.constraint_name
                    AND ccu.constraint_schema = tc.constraint_schema
                WHERE tc.constraint_type = 'FOREIGN KEY'
                AND tc.table_schema = 'public'
                ORDER BY tc.table_name;
            """)

            relationships = cursor.fetchall()

            print("\n========== TABLE RELATIONSHIPS ==========\n")

            for relation in relationships:
                print(
                    f'{relation["table_name"]}.'
                    f'{relation["column_name"]} -> '
                    f'{relation["foreign_table"]}.'
                    f'{relation["foreign_column"]}'
                )

            print("\nDatabase Inspection Completed!")

    except Exception as error:
        print("Inspection Error:", error)

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    inspect_database()
