"""Configuración de pruebas: valores de entorno para poder importar la app sin MySQL.

Ninguna prueba abre conexión a la base de datos: create_engine es perezoso y las
pruebas de 401 se rechazan antes de consultar la BD.
"""

import os

os.environ.setdefault(
    "DATABASE_URL",
    "mysql+pymysql://test:test@localhost:3306/novaros_test?charset=utf8mb4",
)
os.environ.setdefault("SECRET_KEY", "clave-de-pruebas-con-mas-de-32-caracteres-0123456789")
