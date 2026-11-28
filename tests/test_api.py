"""
Pruebas automáticas de la API REST de KanbanLab.

Usa unittest (incluido en Python) y el cliente de pruebas de Flask, con una
base de datos temporal que se borra al terminar cada prueba.

Ejecutar desde la carpeta kanbanlab:
    .venv\\Scripts\\python.exe -m unittest discover -s tests -v
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import crear_app  # noqa: E402


class PruebasApiKanban(unittest.TestCase):
    def setUp(self):
        self.carpeta_temporal = tempfile.TemporaryDirectory()
        ruta_bd = os.path.join(self.carpeta_temporal.name, "prueba.db")
        self.cliente = crear_app(ruta_bd, cargar_ejemplo=False).test_client()

    def tearDown(self):
        self.carpeta_temporal.cleanup()

    # ---------- Funciones auxiliares ----------
    def crear_tablero(self, nombre="Tablero de prueba"):
        respuesta = self.cliente.post("/api/tableros", json={"nombre": nombre})
        self.assertEqual(respuesta.status_code, 201)
        return respuesta.get_json()

    def crear_tarjeta(self, columna_id, titulo, **extra):
        respuesta = self.cliente.post(
            f"/api/columnas/{columna_id}/tarjetas", json={"titulo": titulo, **extra}
        )
        self.assertEqual(respuesta.status_code, 201)
        return respuesta.get_json()

    def titulos_por_columna(self, tablero_id):
        tablero = self.cliente.get(f"/api/tableros/{tablero_id}").get_json()
        return [[t["titulo"] for t in c["tarjetas"]] for c in tablero["columnas"]]

    # ---------- Tableros ----------
    def test_crear_tablero_genera_tres_columnas_iniciales(self):
        tablero = self.crear_tablero()
        titulos = [c["titulo"] for c in tablero["columnas"]]
        self.assertEqual(titulos, ["Pendiente", "En Progreso", "Completado"])

    def test_crear_tablero_sin_nombre_devuelve_400(self):
        respuesta = self.cliente.post("/api/tableros", json={"nombre": "   "})
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("obligatorio", respuesta.get_json()["error"])

    def test_editar_tablero(self):
        tablero = self.crear_tablero()
        respuesta = self.cliente.put(
            f"/api/tableros/{tablero['id']}", json={"nombre": "Nuevo nombre", "descripcion": "Desc"}
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.get_json()["nombre"], "Nuevo nombre")

    def test_tablero_inexistente_devuelve_404(self):
        self.assertEqual(self.cliente.get("/api/tableros/999").status_code, 404)

    def test_eliminar_tablero_borra_en_cascada(self):
        tablero = self.crear_tablero()
        tarjeta = self.crear_tarjeta(tablero["columnas"][0]["id"], "Tarea")
        self.assertEqual(self.cliente.delete(f"/api/tableros/{tablero['id']}").status_code, 200)
        # La tarjeta ya no existe porque se borró junto con su tablero
        respuesta = self.cliente.put(f"/api/tarjetas/{tarjeta['id']}", json={"titulo": "X"})
        self.assertEqual(respuesta.status_code, 404)

    # ---------- Columnas ----------
    def test_crear_renombrar_y_eliminar_columna(self):
        tablero = self.crear_tablero()
        columna = self.cliente.post(
            f"/api/tableros/{tablero['id']}/columnas", json={"titulo": "Revisión"}
        ).get_json()
        self.assertEqual(columna["orden"], 3)

        renombrada = self.cliente.put(f"/api/columnas/{columna['id']}", json={"titulo": "QA"})
        self.assertEqual(renombrada.get_json()["titulo"], "QA")

        self.assertEqual(self.cliente.delete(f"/api/columnas/{columna['id']}").status_code, 200)
        tablero = self.cliente.get(f"/api/tableros/{tablero['id']}").get_json()
        self.assertEqual(len(tablero["columnas"]), 3)

    # ---------- Tarjetas ----------
    def test_crear_tarjeta_con_valores_por_defecto(self):
        tablero = self.crear_tablero()
        tarjeta = self.crear_tarjeta(tablero["columnas"][0]["id"], "Estudiar")
        self.assertEqual(tarjeta["prioridad"], "media")
        self.assertIsNone(tarjeta["fecha_limite"])
        self.assertEqual(tarjeta["orden"], 0)

    def test_prioridad_invalida_devuelve_400(self):
        tablero = self.crear_tablero()
        respuesta = self.cliente.post(
            f"/api/columnas/{tablero['columnas'][0]['id']}/tarjetas",
            json={"titulo": "X", "prioridad": "urgente"},
        )
        self.assertEqual(respuesta.status_code, 400)

    def test_fecha_invalida_devuelve_400(self):
        tablero = self.crear_tablero()
        respuesta = self.cliente.post(
            f"/api/columnas/{tablero['columnas'][0]['id']}/tarjetas",
            json={"titulo": "X", "fecha_limite": "31/12/2026"},
        )
        self.assertEqual(respuesta.status_code, 400)

    def test_editar_tarjeta(self):
        tablero = self.crear_tablero()
        tarjeta = self.crear_tarjeta(tablero["columnas"][0]["id"], "Original")
        respuesta = self.cliente.put(
            f"/api/tarjetas/{tarjeta['id']}",
            json={"titulo": "Editada", "prioridad": "alta", "fecha_limite": "2026-12-17"},
        )
        datos = respuesta.get_json()
        self.assertEqual(datos["titulo"], "Editada")
        self.assertEqual(datos["prioridad"], "alta")
        self.assertEqual(datos["fecha_limite"], "2026-12-17")

    def test_eliminar_tarjeta_reordena_las_restantes(self):
        tablero = self.crear_tablero()
        columna_id = tablero["columnas"][0]["id"]
        a = self.crear_tarjeta(columna_id, "A")
        self.crear_tarjeta(columna_id, "B")
        self.crear_tarjeta(columna_id, "C")
        self.cliente.delete(f"/api/tarjetas/{a['id']}")
        tablero = self.cliente.get(f"/api/tableros/{tablero['id']}").get_json()
        ordenes = [t["orden"] for t in tablero["columnas"][0]["tarjetas"]]
        self.assertEqual(ordenes, [0, 1])

    # ---------- Mover tarjetas (Drag & Drop) ----------
    def test_mover_tarjeta_a_otra_columna(self):
        tablero = self.crear_tablero()
        pendiente, en_progreso, _ = (c["id"] for c in tablero["columnas"])
        a = self.crear_tarjeta(pendiente, "A")
        self.crear_tarjeta(pendiente, "B")
        self.crear_tarjeta(en_progreso, "X")

        respuesta = self.cliente.patch(
            f"/api/tarjetas/{a['id']}/mover", json={"columna_id": en_progreso, "orden": 0}
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(self.titulos_por_columna(tablero["id"]), [["B"], ["A", "X"], []])

    def test_reordenar_dentro_de_la_misma_columna(self):
        tablero = self.crear_tablero()
        pendiente = tablero["columnas"][0]["id"]
        a = self.crear_tarjeta(pendiente, "A")
        self.crear_tarjeta(pendiente, "B")
        self.crear_tarjeta(pendiente, "C")

        self.cliente.patch(f"/api/tarjetas/{a['id']}/mover", json={"columna_id": pendiente, "orden": 2})
        self.assertEqual(self.titulos_por_columna(tablero["id"])[0], ["B", "C", "A"])

    def test_orden_fuera_de_rango_se_ubica_al_final(self):
        tablero = self.crear_tablero()
        pendiente, en_progreso, _ = (c["id"] for c in tablero["columnas"])
        a = self.crear_tarjeta(pendiente, "A")
        self.crear_tarjeta(en_progreso, "X")

        datos = self.cliente.patch(
            f"/api/tarjetas/{a['id']}/mover", json={"columna_id": en_progreso, "orden": 99}
        ).get_json()
        self.assertEqual(datos["orden"], 1)

    def test_no_se_puede_mover_a_otro_tablero(self):
        tablero_1 = self.crear_tablero("Uno")
        tablero_2 = self.crear_tablero("Dos")
        tarjeta = self.crear_tarjeta(tablero_1["columnas"][0]["id"], "A")
        respuesta = self.cliente.patch(
            f"/api/tarjetas/{tarjeta['id']}/mover",
            json={"columna_id": tablero_2["columnas"][0]["id"], "orden": 0},
        )
        self.assertEqual(respuesta.status_code, 400)

    def test_mover_con_datos_invalidos_devuelve_400(self):
        tablero = self.crear_tablero()
        tarjeta = self.crear_tarjeta(tablero["columnas"][0]["id"], "A")
        respuesta = self.cliente.patch(
            f"/api/tarjetas/{tarjeta['id']}/mover", json={"columna_id": "dos", "orden": -1}
        )
        self.assertEqual(respuesta.status_code, 400)


if __name__ == "__main__":
    unittest.main()
