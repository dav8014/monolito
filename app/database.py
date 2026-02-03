from dotenv import load_dotenv, find_dotenv
import os
import mysql.connector
from typing import List, Dict, Any, cast
from mysql.connector.cursor import MySQLCursorDict

# Carga .env desde la raíz
load_dotenv(find_dotenv())

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "david_admin"),
        password=os.getenv("DB_PASSWORD", "dzD3*j*2EcK8d/v4"),
        database=os.getenv("DB_NAME", "concesionario_db"),
        port=int(os.getenv("DB_PORT", "3306")),
        charset="utf8mb4"
    )

def fetch_all_coches() -> List[Dict[str, Any]]:
    """
    Obtiene todos los coches de la base de datos.
    """
    conn = None
    try:
        conn = get_connection()
        cur: MySQLCursorDict
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                "SELECT id, marca, modelo, anio, precio, combustible, estado FROM coches;"
            )
            rows = cast(List[Dict[str, Any]], cur.fetchall())
            return rows
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()


def insert_coche(
    marca: str,
    modelo: str,
    anio: int,
    precio: float,
    combustible: str = 'Gasolina',
    estado: str = 'Disponible'
) -> int:
    """
    Inserta un nuevo coche en la base de datos.
    Retorna el ID del coche insertado.
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO coches (marca, modelo, anio, precio, combustible, estado)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (marca, modelo, anio, precio, combustible, estado)
            )
            conn.commit()
            return cur.lastrowid or 0
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()


def fetch_coche_by_id(coche_id: int) -> Dict[str, Any] | None:
    """
    Obtiene un coche por su ID.
    Retorna un dict con los datos del coche o None si no existe.
    """
    conn = None
    try:
        conn = get_connection()
        cur: MySQLCursorDict
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                "SELECT id, marca, modelo, anio, precio, combustible, estado FROM coches WHERE id = %s",
                (coche_id,)
            )
            result = cur.fetchone()
            return dict(result) if result else None
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()


def update_coche(
    coche_id: int,
    marca: str,
    modelo: str,
    anio: int,
    precio: float,
    combustible: str = 'Gasolina',
    estado: str = 'Disponible'
) -> bool:
    """
    Actualiza los datos de un coche existente.
    Retorna True si se actualizó correctamente, False si no se encontró.
    """
    conn = None
    try:
        # Primero verificar que el coche existe
        coche_actual = fetch_coche_by_id(coche_id)
        if not coche_actual:
            return False
        
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                UPDATE coches 
                SET marca = %s, modelo = %s, anio = %s, precio = %s, combustible = %s, estado = %s
                WHERE id = %s
                """,
                (marca, modelo, anio, precio, combustible, estado, coche_id)
            )
            conn.commit()
            
            # Verificar que la actualización fue exitosa
            cur.execute("SELECT COUNT(*) as cnt FROM coches WHERE id = %s AND marca = %s", (coche_id, marca))
            resultado = cur.fetchone()
            
            return resultado[0] > 0
        finally:
            cur.close()
    except Exception as e:
        print(f"Error al actualizar: {e}")
        return False
    finally:
        if conn:
            conn.close()


def delete_coche(coche_id: int) -> bool:
    """
    Elimina un coche de la base de datos por su ID.
    Retorna True si se eliminó correctamente, False si no se encontró.
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "DELETE FROM coches WHERE id = %s",
                (coche_id,)
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()
