import os
import re
from contextlib import contextmanager
from datetime import timedelta
from decimal import Decimal

import mysql.connector
from mysql.connector import errors as _errores

CONFIG = {
    "host": os.environ.get("DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("DB_PORT", "3306")),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
}
BASE_DATOS = os.environ.get("DB_NAME", "aldeas_donaciones")

RUTA_SCHEMA = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "schema.sql")

_conexion = None


class ErrorConexion(Exception):
    """No se pudo llegar a MySQL (normalmente XAMPP esta apagado)."""


class Duplicado(ValueError):
    """Se intento guardar un valor unico que ya existe."""


def conectar():
    """Abre la conexion y crea la base y las tablas si no existen."""
    global _conexion
    try:
        _conexion = mysql.connector.connect(
            **CONFIG, charset="utf8mb4", connection_timeout=5,
            autocommit=False, use_pure=True)
    except (_errores.Error, RuntimeError, OSError) as error:
        _conexion = None
        raise ErrorConexion(str(error)) from error
    _crear_estructura()


def _crear_estructura():
    if not os.path.exists(RUTA_SCHEMA):
        raise ErrorConexion(
            f"No se encontró schema.sql junto a db.py:\n{RUTA_SCHEMA}")

    with open(RUTA_SCHEMA, encoding="utf-8") as f:
        lineas = [l for l in f.read().splitlines()
                  if not l.strip().startswith("--")]
    sentencias = [s.strip() for s in "\n".join(lineas).split(";")
                  if s.strip()]

    cur = _conexion.cursor()
    try:
        for sentencia in sentencias:
            # El nombre de la base se puede cambiar con DB_NAME.
            sentencia = re.sub(r"\baldeas_donaciones\b", BASE_DATOS,
                               sentencia)
            cur.execute(sentencia)
        _conexion.commit()
    except _errores.Error as error:
        _conexion.rollback()
        raise ErrorConexion(f"No se pudo crear la base de datos: "
                            f"{error}") from error
    finally:
        cur.close()


def _asegurar():
    if _conexion is None:
        raise ErrorConexion("No hay conexión con la base de datos.")
    try:
        _conexion.ping(reconnect=True, attempts=2, delay=1)
    except _errores.Error as error:
        raise ErrorConexion(str(error)) from error


def _normalizar(valor):
    if isinstance(valor, Decimal):
        return int(valor) if valor == valor.to_integral_value() \
            else float(valor)
    if isinstance(valor, timedelta):
        total = int(valor.total_seconds())
        return f"{total // 3600:02d}:{(total % 3600) // 60:02d}:" \
               f"{total % 60:02d}"
    return valor


def consultar(sql, params=()):
    """SELECT: devuelve una lista de diccionarios con tipos de Python."""
    _asegurar()
    cur = _conexion.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        filas = [{k: _normalizar(v) for k, v in fila.items()}
                 for fila in cur.fetchall()]
        _conexion.commit()  # cierra la lectura para ver datos nuevos
        return filas
    except _errores.Error as error:
        raise ValueError(f"Error de base de datos: {error}") from error
    finally:
        cur.close()


@contextmanager
def transaccion():
    """Agrupa varias escrituras: todo se guarda o nada se guarda."""
    _asegurar()
    cur = _conexion.cursor(dictionary=True)
    try:
        yield cur
        _conexion.commit()
    except _errores.IntegrityError as error:
        _conexion.rollback()
        if error.errno == 1062:
            raise Duplicado("Ese dato ya existe en la base de datos.") \
                from error
        raise ValueError(f"No se pudo guardar: {error}") from error
    except _errores.Error as error:
        _conexion.rollback()
        raise ValueError(f"Error de base de datos: {error}") from error
    except Exception:
        _conexion.rollback()
        raise
    finally:
        cur.close()


def cerrar():
    global _conexion
    if _conexion is not None:
        try:
            _conexion.close()
        except _errores.Error:
            pass
        _conexion = None
