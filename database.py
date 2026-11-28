"""
KanbanLab - Capa de persistencia (acceso a datos).

La clase GestorBaseDatos concentra TODAS las consultas SQL del sistema
(patrón Repositorio / DAO). El resto del programa nunca escribe SQL.

Se usa SQLite porque viene incluido en Python: no hay que instalar
ningún servidor de base de datos para ejecutar el proyecto.
"""
import os
import sqlite3
from contextlib import contextmanager

from models import Columna, Tablero, Tarjeta

RUTA_ESQUEMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")
COLUMNAS_INICIALES = ("Pendiente", "En Progreso", "Completado")


class GestorBaseDatos:
    def __init__(self, db_url):
        self.db_url = db_url  # ruta del archivo SQLite (ej: "kanbanlab.db")

    @contextmanager
    def _conectar(self):
        """
        Abre una conexión y la cierra al terminar.
        Si todo sale bien confirma los cambios (COMMIT); si ocurre un error,
        los deshace (ROLLBACK). Así cada operación es una transacción completa.
        """
        conexion = sqlite3.connect(self.db_url)
        conexion.row_factory = sqlite3.Row         # permite leer filas como diccionarios
        conexion.execute("PRAGMA foreign_keys = ON")  # activa ON DELETE CASCADE en SQLite
        try:
            yield conexion
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def inicializar_bd(self):
        """Crea las tablas (si no existen) ejecutando el archivo schema.sql."""
        with open(RUTA_ESQUEMA, encoding="utf-8") as archivo:
            esquema = archivo.read()
        with self._conectar() as conexion:
            conexion.executescript(esquema)

    # ------------------------------------------------------------------
    # Tableros
    # ------------------------------------------------------------------
    def listar_tableros(self):
        with self._conectar() as conexion:
            filas = conexion.execute("SELECT * FROM tableros ORDER BY id").fetchall()
        return [Tablero(**dict(fila)) for fila in filas]

    def obtener_tablero_completo(self, tablero_id):
        """Devuelve el tablero con sus columnas y tarjetas ordenadas, o None si no existe."""
        with self._conectar() as conexion:
            fila = conexion.execute(
                "SELECT * FROM tableros WHERE id = ?", (tablero_id,)
            ).fetchone()
            if fila is None:
                return None
            columnas = conexion.execute(
                "SELECT * FROM columnas WHERE tablero_id = ? ORDER BY orden", (tablero_id,)
            ).fetchall()
            tarjetas = conexion.execute(
                """
                SELECT tarjetas.* FROM tarjetas
                JOIN columnas ON columnas.id = tarjetas.columna_id
                WHERE columnas.tablero_id = ?
                ORDER BY tarjetas.orden
                """,
                (tablero_id,),
            ).fetchall()

        resultado = Tablero(**dict(fila)).to_dict()
        resultado["columnas"] = []
        for fila_columna in columnas:
            columna = Columna(**dict(fila_columna)).to_dict()
            columna["tarjetas"] = [
                Tarjeta(**dict(t)).to_dict() for t in tarjetas if t["columna_id"] == columna["id"]
            ]
            resultado["columnas"].append(columna)
        return resultado

    def crear_tablero(self, nombre, descripcion=""):
        """Crea el tablero junto con sus 3 columnas iniciales (caso de uso <<include>>)."""
        with self._conectar() as conexion:
            cursor = conexion.execute(
                "INSERT INTO tableros (nombre, descripcion) VALUES (?, ?)", (nombre, descripcion)
            )
            tablero_id = cursor.lastrowid
            for orden, titulo in enumerate(COLUMNAS_INICIALES):
                conexion.execute(
                    "INSERT INTO columnas (tablero_id, titulo, orden) VALUES (?, ?, ?)",
                    (tablero_id, titulo, orden),
                )
            fila = conexion.execute("SELECT * FROM tableros WHERE id = ?", (tablero_id,)).fetchone()
        return Tablero(**dict(fila))

    def actualizar_tablero(self, tablero_id, nombre, descripcion):
        with self._conectar() as conexion:
            cursor = conexion.execute(
                "UPDATE tableros SET nombre = ?, descripcion = ? WHERE id = ?",
                (nombre, descripcion, tablero_id),
            )
            if cursor.rowcount == 0:
                return None
            fila = conexion.execute("SELECT * FROM tableros WHERE id = ?", (tablero_id,)).fetchone()
        return Tablero(**dict(fila))

    def eliminar_tablero(self, tablero_id):
        """Borra el tablero; sus columnas y tarjetas se borran en cascada."""
        with self._conectar() as conexion:
            cursor = conexion.execute("DELETE FROM tableros WHERE id = ?", (tablero_id,))
            eliminado = cursor.rowcount > 0
        return eliminado

    # ------------------------------------------------------------------
    # Columnas
    # ------------------------------------------------------------------
    def crear_columna(self, tablero_id, titulo):
        """Agrega una columna al final del tablero. Devuelve None si el tablero no existe."""
        with self._conectar() as conexion:
            existe = conexion.execute("SELECT 1 FROM tableros WHERE id = ?", (tablero_id,)).fetchone()
            if existe is None:
                return None
            orden = conexion.execute(
                "SELECT COALESCE(MAX(orden) + 1, 0) FROM columnas WHERE tablero_id = ?",
                (tablero_id,),
            ).fetchone()[0]
            cursor = conexion.execute(
                "INSERT INTO columnas (tablero_id, titulo, orden) VALUES (?, ?, ?)",
                (tablero_id, titulo, orden),
            )
            fila = conexion.execute(
                "SELECT * FROM columnas WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return Columna(**dict(fila))

    def actualizar_columna(self, columna_id, titulo):
        with self._conectar() as conexion:
            cursor = conexion.execute(
                "UPDATE columnas SET titulo = ? WHERE id = ?", (titulo, columna_id)
            )
            if cursor.rowcount == 0:
                return None
            fila = conexion.execute("SELECT * FROM columnas WHERE id = ?", (columna_id,)).fetchone()
        return Columna(**dict(fila))

    def eliminar_columna(self, columna_id):
        """Borra la columna (y sus tarjetas) y corre una posición a las columnas siguientes."""
        with self._conectar() as conexion:
            columna = conexion.execute(
                "SELECT * FROM columnas WHERE id = ?", (columna_id,)
            ).fetchone()
            if columna is None:
                return False
            conexion.execute("DELETE FROM columnas WHERE id = ?", (columna_id,))
            conexion.execute(
                "UPDATE columnas SET orden = orden - 1 WHERE tablero_id = ? AND orden > ?",
                (columna["tablero_id"], columna["orden"]),
            )
        return True

    # ------------------------------------------------------------------
    # Tarjetas
    # ------------------------------------------------------------------
    def crear_tarjeta(self, columna_id, datos):
        """Crea la tarjeta al final de la columna. Devuelve None si la columna no existe."""
        with self._conectar() as conexion:
            existe = conexion.execute("SELECT 1 FROM columnas WHERE id = ?", (columna_id,)).fetchone()
            if existe is None:
                return None
            orden = conexion.execute(
                "SELECT COALESCE(MAX(orden) + 1, 0) FROM tarjetas WHERE columna_id = ?",
                (columna_id,),
            ).fetchone()[0]
            cursor = conexion.execute(
                """
                INSERT INTO tarjetas (columna_id, titulo, descripcion, prioridad, fecha_limite, orden)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    columna_id,
                    datos["titulo"],
                    datos["descripcion"],
                    datos["prioridad"],
                    datos["fecha_limite"],
                    orden,
                ),
            )
            fila = conexion.execute(
                "SELECT * FROM tarjetas WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return Tarjeta(**dict(fila))

    def actualizar_tarjeta(self, tarjeta_id, datos):
        with self._conectar() as conexion:
            cursor = conexion.execute(
                """
                UPDATE tarjetas
                SET titulo = ?, descripcion = ?, prioridad = ?, fecha_limite = ?
                WHERE id = ?
                """,
                (
                    datos["titulo"],
                    datos["descripcion"],
                    datos["prioridad"],
                    datos["fecha_limite"],
                    tarjeta_id,
                ),
            )
            if cursor.rowcount == 0:
                return None
            fila = conexion.execute("SELECT * FROM tarjetas WHERE id = ?", (tarjeta_id,)).fetchone()
        return Tarjeta(**dict(fila))

    def mover_tarjeta(self, tarjeta_id, nueva_columna_id, nuevo_orden):
        """
        Mueve una tarjeta a otra columna (o a otra posición de la misma columna).
        Ver Diagrama de Secuencia "Mover una Tarjeta" en docs/DIAGRAMAS_UML.md.

        Devuelve None si la tarjeta o la columna no existen.
        Lanza ValueError si la columna destino pertenece a otro tablero.
        """
        with self._conectar() as conexion:
            tarjeta = conexion.execute(
                """
                SELECT tarjetas.*, columnas.tablero_id FROM tarjetas
                JOIN columnas ON columnas.id = tarjetas.columna_id
                WHERE tarjetas.id = ?
                """,
                (tarjeta_id,),
            ).fetchone()
            destino = conexion.execute(
                "SELECT * FROM columnas WHERE id = ?", (nueva_columna_id,)
            ).fetchone()
            if tarjeta is None or destino is None:
                return None
            if destino["tablero_id"] != tarjeta["tablero_id"]:
                raise ValueError("No se puede mover una tarjeta a una columna de otro tablero.")

            # Paso 1: "sacar" la tarjeta de su columna actual, cerrando el hueco que deja.
            conexion.execute(
                "UPDATE tarjetas SET orden = orden - 1 WHERE columna_id = ? AND orden > ?",
                (tarjeta["columna_id"], tarjeta["orden"]),
            )
            # Paso 2: limitar la posición pedida a un valor válido (0 .. cantidad de tarjetas).
            cantidad = conexion.execute(
                "SELECT COUNT(*) FROM tarjetas WHERE columna_id = ? AND id != ?",
                (nueva_columna_id, tarjeta_id),
            ).fetchone()[0]
            nuevo_orden = max(0, min(nuevo_orden, cantidad))
            # Paso 3: abrir un hueco en la posición de destino.
            conexion.execute(
                "UPDATE tarjetas SET orden = orden + 1 WHERE columna_id = ? AND orden >= ? AND id != ?",
                (nueva_columna_id, nuevo_orden, tarjeta_id),
            )
            # Paso 4: ubicar la tarjeta en su nueva columna y posición.
            conexion.execute(
                "UPDATE tarjetas SET columna_id = ?, orden = ? WHERE id = ?",
                (nueva_columna_id, nuevo_orden, tarjeta_id),
            )
            fila = conexion.execute("SELECT * FROM tarjetas WHERE id = ?", (tarjeta_id,)).fetchone()
        return Tarjeta(**dict(fila))

    def eliminar_tarjeta(self, tarjeta_id):
        """Borra la tarjeta y sube una posición a las tarjetas que estaban debajo."""
        with self._conectar() as conexion:
            tarjeta = conexion.execute(
                "SELECT * FROM tarjetas WHERE id = ?", (tarjeta_id,)
            ).fetchone()
            if tarjeta is None:
                return False
            conexion.execute("DELETE FROM tarjetas WHERE id = ?", (tarjeta_id,))
            conexion.execute(
                "UPDATE tarjetas SET orden = orden - 1 WHERE columna_id = ? AND orden > ?",
                (tarjeta["columna_id"], tarjeta["orden"]),
            )
        return True

    # ------------------------------------------------------------------
    # Datos de ejemplo
    # ------------------------------------------------------------------
    def cargar_datos_ejemplo(self):
        """Crea un tablero de demostración, solo si la base de datos está vacía."""
        if self.listar_tableros():
            return
        tablero = self.crear_tablero(
            "Prácticas de Laboratorio", "Tablero de ejemplo para organizar el proyecto final."
        )
        columnas = self.obtener_tablero_completo(tablero.id)["columnas"]
        pendiente, en_progreso, completado = (c["id"] for c in columnas)
        ejemplos = [
            (completado, "Leer lineamientos y rúbrica", "Revisar los entregables de la materia.", "media", None),
            (completado, "Completar ficha de propuesta", "Pasar el contenido a la plantilla Word.", "alta", None),
            (en_progreso, "Desarrollar KanbanLab", "Backend en Flask y frontend en JavaScript.", "alta", "2026-12-07"),
            (pendiente, "Documentar pruebas", "Registrar los casos de prueba y sus resultados.", "media", "2026-12-12"),
            (pendiente, "Armar la presentación", "Parte comercial y parte técnica.", "media", "2026-12-15"),
            (pendiente, "Grabar la demo", "Video corto de respaldo para el final.", "baja", "2026-12-16"),
        ]
        for columna_id, titulo, descripcion, prioridad, fecha_limite in ejemplos:
            self.crear_tarjeta(
                columna_id,
                {
                    "titulo": titulo,
                    "descripcion": descripcion,
                    "prioridad": prioridad,
                    "fecha_limite": fecha_limite,
                },
            )
