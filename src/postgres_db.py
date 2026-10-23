import os
from typing import Dict, List, Optional

import psycopg2
import psycopg2.extras
from psycopg2 import sql

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5436")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "supabase_local")

def get_connection():
    if not DB_PASSWORD:
        raise RuntimeError("Configure DB_PASSWORD no ambiente antes de conectar ao PostgreSQL.")
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        dbname=DB_NAME
    )

def execute_query(query: str, params: tuple = ()) -> List[Dict]:
    with get_connection() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(query, params)
            return cur.fetchall()

def execute_insert(table: str, data: Dict) -> Dict:
    if not data:
        raise ValueError("O registro precisa conter ao menos uma coluna.")
    columns = list(data)
    query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING *").format(
        sql.Identifier(table),
        sql.SQL(", ").join(map(sql.Identifier, columns)),
        sql.SQL(", ").join(sql.Placeholder() for _ in columns),
    )
    with get_connection() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(query, tuple(data[column] for column in columns))
            conn.commit()
            return dict(cur.fetchone())

def execute_update(table: str, data: Dict, filters: Dict) -> List[Dict]:
    if not data or not filters:
        raise ValueError("Atualização exige dados e filtros.")
    columns = list(data)
    filter_columns = list(filters)
    query = sql.SQL("UPDATE {} SET {} WHERE {} RETURNING *").format(
        sql.Identifier(table),
        sql.SQL(", ").join(
            sql.SQL("{} = %s").format(sql.Identifier(column)) for column in columns
        ),
        sql.SQL(" AND ").join(
            sql.SQL("{} = %s").format(sql.Identifier(column)) for column in filter_columns
        ),
    )
    params = tuple(data[column] for column in columns) + tuple(
        filters[column] for column in filter_columns
    )
    with get_connection() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(query, params)
            conn.commit()
            return [dict(row) for row in cur.fetchall()]

def execute_delete(table: str, filters: Dict) -> int:
    if not filters:
        raise ValueError("Exclusão exige ao menos um filtro.")
    columns = list(filters)
    query = sql.SQL("DELETE FROM {} WHERE {}").format(
        sql.Identifier(table),
        sql.SQL(" AND ").join(
            sql.SQL("{} = %s").format(sql.Identifier(column)) for column in columns
        ),
    )
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, tuple(filters[column] for column in columns))
            conn.commit()
            return cur.rowcount

def _get_table_rows(table: str, filters: Optional[Dict] = None) -> List[Dict]:
    query = sql.SQL("SELECT * FROM {}").format(sql.Identifier(table))
    params = ()
    if filters:
        columns = list(filters)
        query += sql.SQL(" WHERE {} ").format(
            sql.SQL(" AND ").join(
                sql.SQL("{} = %s").format(sql.Identifier(column)) for column in columns
            )
        )
        params = tuple(filters[column] for column in columns)
    with get_connection() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]


def get_alunos(filters: Optional[Dict] = None) -> List[Dict]:
    return _get_table_rows("alunos", filters)

def get_professores(filters: Optional[Dict] = None):
    return _get_table_rows("professores", filters)

def get_ocorrencias(filters: Optional[Dict] = None):
    return _get_table_rows("ocorrencias", filters)