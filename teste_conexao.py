import os

import psycopg2


def main():
    password = os.getenv("DB_PASSWORD")
    if not password:
        raise SystemExit("Configure DB_PASSWORD no ambiente antes de testar a conexao.")

    with psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5436"),
        user=os.getenv("DB_USER", "postgres"),
        password=password,
        dbname=os.getenv("DB_NAME", "supabase_local"),
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version()")
            print("Conexao PostgreSQL OK:", cursor.fetchone()[0])


if __name__ == "__main__":
    main()