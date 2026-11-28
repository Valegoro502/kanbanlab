# Reporte de Pruebas — KanbanLab

Documento de verificación funcional y técnica correspondiente al requisito *"realizar etapas de prueba y documentar su resultado"* de **Prácticas de Laboratorio (Tecnicatura en Programación de Computadoras - UB)**.

---

## 1. Estrategia de Pruebas

La validación del producto se dividió en dos niveles complementarios:

1. **Pruebas Automáticas de API y Base de Datos (`unittest`):** Verifican de forma aislada cada endpoint HTTP del backend Flask y las operaciones SQL de `GestorBaseDatos` (incluyendo validaciones de errores `400`/`404`, integridad referencial `ON DELETE CASCADE` y recálculo de posiciones). Cada prueba crea una base de datos SQLite temporal limpia y la elimina al finalizar.
2. **Pruebas Funcionales Integrales en Navegador (End-to-End):** Verifican el sistema completo en ejecución real (`Frontend JS + API Flask + SQLite`), comprobando interfaz gráfica, eventos nativos *Drag & Drop*, persistencia tras recargar la página, filtros dinámicos y ausencia de errores en consola.

---

## 2. Etapa 1 — Pruebas Automáticas de Backend (`tests/test_api.py`)

### Comando de ejecución
```powershell
cd kanbanlab
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### Casos evaluados y resultados

| ID | Caso de Prueba | Acción / Entrada | Resultado Esperado | Estado |
| :---: | :--- | :--- | :--- | :---: |
| **PA-01** | Columnas iniciales al crear tablero | `POST /api/tableros` con nombre válido | Código `201` y creación automática de *Pendiente*, *En Progreso* y *Completado* | **APROBADO** |
| **PA-02** | Validación de tablero sin nombre | `POST /api/tableros` con `"   "` | Código `400` informando que el nombre es obligatorio | **APROBADO** |
| **PA-03** | Edición de tablero | `PUT /api/tableros/<id>` con nuevo nombre y descripción | Código `200` y datos actualizados | **APROBADO** |
| **PA-04** | Consulta de tablero inexistente | `GET /api/tableros/999` | Código `404` (*Tablero no encontrado*) | **APROBADO** |
| **PA-05** | Borrado en cascada de tablero | `DELETE /api/tableros/<id>` teniendo columnas y tarjetas | Código `200`; las columnas y tarjetas asociadas dejan de existir (`404`) | **APROBADO** |
| **PA-06** | Ciclo completo de columna | `POST`, `PUT` y `DELETE` sobre una columna nueva | Alta en posición final, renombrado y baja reacomodando el orden | **APROBADO** |
| **PA-07** | Alta de tarjeta con valores por defecto | `POST /api/columnas/<id>/tarjetas` solo con título | Código `201`, prioridad `"media"`, fecha `null` y orden `0` | **APROBADO** |
| **PA-08** | Rechazo de prioridad inválida | `POST` con `prioridad: "urgente"` | Código `400` solicitando `baja`, `media` o `alta` | **APROBADO** |
| **PA-09** | Rechazo de formato de fecha inválido | `POST` con `fecha_limite: "31/12/2026"` | Código `400` exigiendo formato ISO `AAAA-MM-DD` | **APROBADO** |
| **PA-10** | Edición completa de tarjeta | `PUT /api/tarjetas/<id>` cambiando título, prioridad y fecha | Código `200` con los nuevos valores persistidos | **APROBADO** |
| **PA-11** | Reordenamiento al eliminar tarjeta | Crear tarjetas `A, B, C` y borrar `A` | Las tarjetas restantes pasan a tener orden continuo `[0, 1]` | **APROBADO** |
| **PA-12** | Movimiento de tarjeta entre columnas | `PATCH /api/tarjetas/<id>/mover` de *Pendiente* a *En Progreso* | Código `200`; se cierra el hueco en origen y se inserta en la posición indicada de destino | **APROBADO** |
| **PA-13** | Reordenamiento dentro de la misma columna | Mover tarjeta `A` de posición `0` a `2` en su misma columna | Código `200`; orden final resultante `[B, C, A]` | **APROBADO** |
| **PA-14** | Ajuste de orden fuera de rango | `PATCH .../mover` enviando `orden: 99` | Código `200`; la tarjeta se ubica de forma segura al final de la columna | **APROBADO** |
| **PA-15** | Bloqueo de movimiento entre distintos tableros | Intentar mover tarjeta de `Tablero 1` a columna de `Tablero 2` | Código `400` impidiendo inconsistencia entre tableros | **APROBADO** |
| **PA-16** | Validación de tipos al mover tarjeta | Enviar `columna_id` de texto u `orden` negativo | Código `400` rechazando parámetros inválidos | **APROBADO** |

**Resumen Etapa 1:** `16 ejecutadas — 16 aprobadas — 0 fallidas (OK)`.

---

## 3. Etapa 2 — Pruebas Funcionales Integrales en Navegador (GUI)

Ejecutadas sobre la aplicación corriendo en `http://127.0.0.1:5000`.

| ID | Escenario Funcional | Pasos Realizados | Resultado Obtenido | Estado |
| :---: | :--- | :--- | :--- | :---: |
| **PF-01** | Carga inicial y diseño visual | Abrir `http://127.0.0.1:5000` por primera vez | Se visualiza el tablero inicial *Prácticas de Laboratorio* con sus 3 columnas, etiquetas de color (*Alta/Media/Baja*) y fechas formateadas `dd/mm/aaaa` sin solapamientos | **APROBADO** |
| **PF-02** | *Drag & Drop* entre columnas + persistencia | Arrastrar *"Grabar la demo"* de *Pendiente* a *En Progreso* y recargar la página (`F5`) | Aparece aviso *"Cambio guardado ✓"* y tras recargar el navegador la tarjeta permanece en *En Progreso* | **APROBADO** |
| **PF-03** | *Drag & Drop* en la misma columna | Arrastrar *"Armar la presentación"* encima de *"Documentar pruebas"* en *Pendiente* y recargar | Se actualiza el orden visual y se conserva en la base de datos luego de recargar | **APROBADO** |
| **PF-04** | Creación de tarjeta desde modal | Clic en `+ Agregar tarjeta`, cargar *"Tarea de prueba"*, prioridad *Alta* y fecha `2026-12-20` | Se cierra el modal, aparece aviso de confirmación y se muestra la tarjeta con etiqueta roja `ALTA` | **APROBADO** |
| **PF-05** | Cambio de columna por selector y baja | Abrir *"Tarea de prueba"*, cambiar selector *Columna* a *Completado*, guardar; luego reabrir y pulsar *Eliminar* | La tarjeta se traslada sin necesidad de arrastrar, y al confirmar el diálogo desaparece del tablero | **APROBADO** |
| **PF-06** | Búsqueda por texto y filtro de prioridad | Escribir `"demo"` en el buscador; limpiar y elegir *"Prioridad alta"* | Muestra únicamente las tarjetas coincidentes y actualiza los contadores de cada columna en formato `visibles/total` | **APROBADO** |
| **PF-07** | Alta, renombrado y baja de columna | Crear columna *"Revisión"* con `+ Columna`, renombrarla con `✎` a *"QA"* y eliminarla con `✕` | La columna se agrega a la derecha, actualiza su encabezado y se elimina tras confirmar | **APROBADO** |
| **PF-08** | Alta y eliminación de tablero secundario | Crear *"Tablero 2"* con `+ Nuevo tablero` y luego eliminarlo desde la barra superior | Se crean sus 3 columnas vacías, cambia el selector activo y al borrarlo vuelve automáticamente al tablero principal | **APROBADO** |
| **PF-09** | Inspección de consola y red | Revisar herramientas de desarrollador del navegador durante los pasos `PF-01` a `PF-08` | `0` errores de JavaScript en consola y todas las peticiones HTTP respondidas con `200`/`201`/`304` | **APROBADO** |

**Resumen Etapa 2:** `9 escenarios ejecutados — 9 aprobados — 0 errores en consola`.

![Captura del tablero verificado](captura_tablero.png)
