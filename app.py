"""
KanbanLab - Backend (API REST con Flask).

Capa de negocio: recibe las peticiones HTTP del frontend, valida los datos
y delega el guardado en GestorBaseDatos (database.py).
Las rutas coinciden con la tabla "Endpoints de la API REST" de docs/DIAGRAMAS_UML.md.

Ejecutar en modo desarrollo:  python app.py   ->  http://127.0.0.1:5000
"""
import os
from datetime import date

from flask import Flask, jsonify, request

from database import GestorBaseDatos
from models import PRIORIDADES_VALIDAS

CARPETA_BASE = os.path.dirname(os.path.abspath(__file__))
RUTA_BD_POR_DEFECTO = os.path.join(CARPETA_BASE, "kanbanlab.db")


class ErrorValidacion(Exception):
    """Se lanza cuando los datos enviados por el cliente no son válidos (HTTP 400)."""


# ----------------------------------------------------------------------
# Funciones de validación de datos de entrada
# ----------------------------------------------------------------------
def leer_json():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        raise ErrorValidacion("El cuerpo de la petición debe ser un objeto JSON.")
    return datos


def validar_texto(datos, campo, obligatorio=False, largo_maximo=100):
    valor = datos.get(campo) or ""
    if not isinstance(valor, str):
        raise ErrorValidacion(f"El campo '{campo}' debe ser texto.")
    valor = valor.strip()
    if obligatorio and not valor:
        raise ErrorValidacion(f"El campo '{campo}' es obligatorio.")
    if len(valor) > largo_maximo:
        raise ErrorValidacion(f"El campo '{campo}' no puede superar los {largo_maximo} caracteres.")
    return valor


def validar_entero(datos, campo):
    valor = datos.get(campo)
    if not isinstance(valor, int) or isinstance(valor, bool) or valor < 0:
        raise ErrorValidacion(f"El campo '{campo}' debe ser un número entero mayor o igual a 0.")
    return valor


def validar_datos_tarjeta(datos):
    prioridad = datos.get("prioridad") or "media"
    if prioridad not in PRIORIDADES_VALIDAS:
        raise ErrorValidacion("La prioridad debe ser 'baja', 'media' o 'alta'.")

    fecha_limite = datos.get("fecha_limite") or None
    if fecha_limite is not None:
        try:
            fecha_limite = date.fromisoformat(fecha_limite).isoformat()
        except (TypeError, ValueError):
            raise ErrorValidacion("La fecha límite debe tener el formato AAAA-MM-DD.")

    return {
        "titulo": validar_texto(datos, "titulo", obligatorio=True),
        "descripcion": validar_texto(datos, "descripcion", largo_maximo=500),
        "prioridad": prioridad,
        "fecha_limite": fecha_limite,
    }


def no_encontrado(recurso):
    return jsonify({"error": f"{recurso} no encontrado."}), 404


# ----------------------------------------------------------------------
# Creación de la aplicación y definición de rutas
# ----------------------------------------------------------------------
def crear_app(ruta_bd=None, cargar_ejemplo=True):
    app = Flask(__name__, static_folder="static", static_url_path="")
    app.json.ensure_ascii = False  # devuelve los acentos tal cual en el JSON

    bd = GestorBaseDatos(ruta_bd or os.environ.get("KANBANLAB_BD", RUTA_BD_POR_DEFECTO))
    bd.inicializar_bd()
    if cargar_ejemplo:
        bd.cargar_datos_ejemplo()

    @app.errorhandler(ErrorValidacion)
    def manejar_error_validacion(error):
        return jsonify({"error": str(error)}), 400

    @app.errorhandler(404)
    def manejar_ruta_inexistente(error):
        return jsonify({"error": "Recurso no encontrado."}), 404

    @app.get("/")
    def inicio():
        """Entrega la interfaz gráfica (frontend)."""
        return app.send_static_file("index.html")

    # ----------------------------- Tableros -----------------------------
    @app.get("/api/tableros")
    def listar_tableros():
        return jsonify([tablero.to_dict() for tablero in bd.listar_tableros()])

    @app.post("/api/tableros")
    def crear_tablero():
        datos = leer_json()
        nombre = validar_texto(datos, "nombre", obligatorio=True)
        descripcion = validar_texto(datos, "descripcion", largo_maximo=500)
        tablero = bd.crear_tablero(nombre, descripcion)
        return jsonify(bd.obtener_tablero_completo(tablero.id)), 201

    @app.get("/api/tableros/<int:tablero_id>")
    def obtener_tablero(tablero_id):
        tablero = bd.obtener_tablero_completo(tablero_id)
        if tablero is None:
            return no_encontrado("Tablero")
        return jsonify(tablero)

    @app.put("/api/tableros/<int:tablero_id>")
    def actualizar_tablero(tablero_id):
        datos = leer_json()
        nombre = validar_texto(datos, "nombre", obligatorio=True)
        descripcion = validar_texto(datos, "descripcion", largo_maximo=500)
        tablero = bd.actualizar_tablero(tablero_id, nombre, descripcion)
        if tablero is None:
            return no_encontrado("Tablero")
        return jsonify(tablero.to_dict())

    @app.delete("/api/tableros/<int:tablero_id>")
    def eliminar_tablero(tablero_id):
        if not bd.eliminar_tablero(tablero_id):
            return no_encontrado("Tablero")
        return jsonify({"mensaje": "Tablero eliminado."})

    # ----------------------------- Columnas -----------------------------
    @app.post("/api/tableros/<int:tablero_id>/columnas")
    def crear_columna(tablero_id):
        titulo = validar_texto(leer_json(), "titulo", obligatorio=True, largo_maximo=50)
        columna = bd.crear_columna(tablero_id, titulo)
        if columna is None:
            return no_encontrado("Tablero")
        return jsonify(columna.to_dict()), 201

    @app.put("/api/columnas/<int:columna_id>")
    def actualizar_columna(columna_id):
        titulo = validar_texto(leer_json(), "titulo", obligatorio=True, largo_maximo=50)
        columna = bd.actualizar_columna(columna_id, titulo)
        if columna is None:
            return no_encontrado("Columna")
        return jsonify(columna.to_dict())

    @app.delete("/api/columnas/<int:columna_id>")
    def eliminar_columna(columna_id):
        if not bd.eliminar_columna(columna_id):
            return no_encontrado("Columna")
        return jsonify({"mensaje": "Columna eliminada."})

    # ----------------------------- Tarjetas -----------------------------
    @app.post("/api/columnas/<int:columna_id>/tarjetas")
    def crear_tarjeta(columna_id):
        tarjeta = bd.crear_tarjeta(columna_id, validar_datos_tarjeta(leer_json()))
        if tarjeta is None:
            return no_encontrado("Columna")
        return jsonify(tarjeta.to_dict()), 201

    @app.put("/api/tarjetas/<int:tarjeta_id>")
    def actualizar_tarjeta(tarjeta_id):
        tarjeta = bd.actualizar_tarjeta(tarjeta_id, validar_datos_tarjeta(leer_json()))
        if tarjeta is None:
            return no_encontrado("Tarjeta")
        return jsonify(tarjeta.to_dict())

    @app.patch("/api/tarjetas/<int:tarjeta_id>/mover")
    def mover_tarjeta(tarjeta_id):
        datos = leer_json()
        columna_id = validar_entero(datos, "columna_id")
        orden = validar_entero(datos, "orden")
        try:
            tarjeta = bd.mover_tarjeta(tarjeta_id, columna_id, orden)
        except ValueError as error:
            raise ErrorValidacion(str(error))
        if tarjeta is None:
            return no_encontrado("Tarjeta o columna")
        return jsonify(tarjeta.to_dict())

    @app.delete("/api/tarjetas/<int:tarjeta_id>")
    def eliminar_tarjeta(tarjeta_id):
        if not bd.eliminar_tarjeta(tarjeta_id):
            return no_encontrado("Tarjeta")
        return jsonify({"mensaje": "Tarjeta eliminada."})

    return app


if __name__ == "__main__":
    crear_app().run(debug=True)
