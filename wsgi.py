"""
Punto de entrada WSGI para servidores de producción (ej. PythonAnywhere).

PythonAnywhere busca por convención una variable llamada `application`.
"""
import os
import sys

CARPETA_PROYECTO = os.path.dirname(os.path.abspath(__file__))
if CARPETA_PROYECTO not in sys.path:
    sys.path.insert(0, CARPETA_PROYECTO)

from app import crear_app  # noqa: E402

application = crear_app()
