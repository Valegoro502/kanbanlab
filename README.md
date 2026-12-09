# KanbanLab

**Sistema web Full Stack de organización visual de tareas basado en tableros Kanban.**

Trabajo final desarrollado para la asignatura **Prácticas de Laboratorio** — *Tecnicatura en Programación de Computadoras (Plan 560), Universidad de Belgrano*.

- **Aplicación online en vivo:** [https://valegoro502.pythonanywhere.com/](https://valegoro502.pythonanywhere.com/)
- **Repositorio de código:** [https://github.com/Valegoro502/kanbanlab](https://github.com/Valegoro502/kanbanlab)

![Vista general de KanbanLab](docs/captura_tablero.png)

---

## 1. Descripción del Producto

**KanbanLab** es una aplicación web ligera e intuitiva que permite organizar proyectos y actividades cotidianas mediante **tableros de trabajo**, **columnas de estado** (*Pendiente*, *En Progreso*, *Completado* o columnas personalizadas) y **tarjetas de tareas** que pueden moverse y reordenarse visualmente con **arrastrar y soltar (*Drag & Drop*)**, almacenando todos los cambios de forma persistente en una base de datos relacional.

### Funcionalidades principales
- **Gestión de Tableros (CRUD):** Crear múltiples tableros independientes (cada uno se inicializa automáticamente con 3 columnas base), editar su nombre/descripción, alternar entre ellos y eliminarlos en cascada.
- **Gestión de Columnas:** Agregar nuevas etapas de flujo, renombrarlas o eliminarlas.
- **Gestión de Tarjetas (CRUD):** Crear, editar y eliminar tareas con título, descripción opcional, etiqueta visual de prioridad (*Baja*, *Media*, *Alta*) y fecha límite opcional (destacada en rojo cuando está vencida).
- **Movimiento Visual (*Drag & Drop*) y Accesible:** Arrastrar tarjetas entre columnas o reordenarlas verticalmente dentro de una misma columna con guardado inmediato en la base de datos, además de contar con un selector de columna dentro del formulario de edición para uso con teclado o pantallas móviles.
- **Búsqueda y Filtrado Instantáneo:** Filtrar tarjetas en tiempo real por texto libre (título o descripción) y por nivel de prioridad, mostrando contadores dinámicos `visibles/total` en cada columna.

---

## 2. Arquitectura y Tecnologías Utilizadas

El sistema implementa una arquitectura cliente-servidor en **3 capas** bien diferenciadas, priorizando código limpio, legible y sin dependencias innecesarias:

| Capa | Tecnología | Rol en el sistema |
| :--- | :--- | :--- |
| **Presentación (Frontend GUI)** | HTML5, CSS3, JavaScript puro (*Vanilla JS*) | Renderizado dinámico del DOM, ventanas modales nativas `<dialog>`, API estándar HTML5 *Drag & Drop* y consumo asíncrono mediante `fetch()`. |
| **Negocio / Controladores (Backend)** | Python 3 + Flask (`3.1.3`) | Exposición de API REST en formato JSON, validación de datos de entrada y manejo uniforme de códigos de estado HTTP (`200`, `201`, `400`, `404`). |
| **Persistencia (Base de Datos)** | SQLite 3 (Relacional en 3FN) | Almacenamiento transaccional (`COMMIT`/`ROLLBACK`) con integridad referencial activa (`ON DELETE CASCADE`) a través de la clase repositorio `GestorBaseDatos`. |
| **Despliegue Cloud** | PythonAnywhere (WSGI) | Publicación web activa en [https://valegoro502.pythonanywhere.com/](https://valegoro502.pythonanywhere.com/) mediante el conector estándar `wsgi.py`. |

### Herramientas de desarrollo y declaración de uso de IA
- **Control de versiones:** Git y GitHub.
- **Pruebas automatizadas:** Módulo estándar `unittest` de Python + cliente de pruebas de Flask.
- **Uso de Inteligencia Artificial:** En cumplimiento con los lineamientos de la cátedra, se declara la utilización de asistencia de IA (**Google Antigravity**) como herramienta de apoyo durante la planificación, modelado UML, generación asistida de código base, redacción de pruebas y documentación técnica, bajo revisión y validación funcional del alumno.

---

## 3. Diseño de Software y API REST

Toda la documentación de modelado de software se encuentra disponible en **[docs/DIAGRAMAS_UML.md](docs/DIAGRAMAS_UML.md)**, incluyendo:
1. Diagrama de Casos de Uso
2. Diagrama de Arquitectura en 3 Capas
3. Diagrama de Clases UML (`Tablero`, `Columna`, `Tarjeta`, `GestorBaseDatos`)
4. Diagrama Entidad-Relación (DER en Tercera Forma Normal)
5. Diagrama de Secuencia del movimiento de tarjetas
6. Diagrama de Estados del ciclo de vida de una tarea

### Resumen de Endpoints de la API REST

| Método | Ruta | Descripción |
| :---: | :--- | :--- |
| `GET` | `/api/tableros` | Lista todos los tableros existentes |
| `POST` | `/api/tableros` | Crea un tablero nuevo junto con sus 3 columnas iniciales |
| `GET` | `/api/tableros/<id>` | Devuelve el tablero completo con columnas y tarjetas ordenadas |
| `PUT` | `/api/tableros/<id>` | Actualiza nombre y descripción del tablero |
| `DELETE` | `/api/tableros/<id>` | Elimina el tablero y todo su contenido en cascada |
| `POST` | `/api/tableros/<id>/columnas` | Crea una nueva columna al final del tablero |
| `PUT` | `/api/columnas/<id>` | Renombra una columna existente |
| `DELETE` | `/api/columnas/<id>` | Elimina una columna y reacomoda el orden de las restantes |
| `POST` | `/api/columnas/<id>/tarjetas` | Crea una tarjeta al final de la columna indicada |
| `PUT` | `/api/tarjetas/<id>` | Actualiza título, descripción, prioridad y fecha límite |
| `PATCH` | `/api/tarjetas/<id>/mover` | Mueve una tarjeta de columna y/o actualiza su orden vertical |
| `DELETE` | `/api/tarjetas/<id>` | Elimina una tarjeta y reordena las restantes |

### Estructura del proyecto

```text
kanbanlab/
├── app.py                        # Aplicación Flask y rutas de la API REST
├── database.py                   # Clase GestorBaseDatos (consultas SQL y transacciones)
├── models.py                     # Clases de dominio: Tablero, Columna y Tarjeta
├── schema.sql                    # Definición de tablas SQLite e índices
├── wsgi.py                       # Punto de entrada WSGI para producción (PythonAnywhere)
├── requirements.txt              # Dependencias de Python
├── static/
│   ├── index.html                # Estructura visual del tablero y diálogos modales
│   ├── styles.css                # Estilos responsive y etiquetas de prioridad
│   └── app.js                    # Lógica del cliente, Fetch API, filtros y Drag & Drop
├── tests/
│   └── test_api.py               # 16 pruebas automáticas de backend y base de datos
└── docs/
    ├── DIAGRAMAS_UML.md          # Modelado completo del sistema en Mermaid/UML
    ├── PRUEBAS.md                # Reporte detallado de pruebas automáticas y funcionales
    └── captura_tablero.png       # Evidencia visual de la interfaz en ejecución
```

---

## 4. Guía de Instalación y Ejecución Local

### Requisitos previos
- **Python 3.10 o superior** instalado (incluye `sqlite3` de fábrica).

### Pasos en Windows (PowerShell)
```powershell
# 1. Entrar en la carpeta del proyecto
cd kanbanlab

# 2. Crear el entorno virtual aislado
python -m venv .venv

# 3. Instalar dependencias (Flask)
.venv\Scripts\python.exe -m pip install -r requirements.txt

# 4. Iniciar el servidor local
.venv\Scripts\python.exe app.py
```

### Pasos en Linux / macOS
```bash
cd kanbanlab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Una vez iniciado, abrí en tu navegador: **http://127.0.0.1:5000**

*(La primera vez que se inicia la aplicación se crea automáticamente el archivo `kanbanlab.db` con un tablero demostrativo precargado).*

---

## 5. Manual de Uso

1. **Cambiar o crear tableros:** Desde la barra superior podés alternar entre tus tableros con el menú desplegable, crear uno nuevo con **`+ Nuevo tablero`**, editar su nombre/descripción con **`Editar`** o borrarlo con **`Eliminar`**.
2. **Administrar columnas:** Usá **`+ Columna`** para sumar una nueva etapa al final del tablero. En el encabezado de cada columna disponés del ícono **`✎`** para renombrarla y **`✕`** para eliminarla.
3. **Crear tarjetas:** Hacé clic en **`+ Agregar tarjeta`** al pie de cualquier columna, completá el título (obligatorio) y opcionalmente descripción, prioridad (*Baja*, *Media*, *Alta*) y fecha límite.
4. **Mover y reordenar tarjetas:**
   - **Con mouse (*Drag & Drop*):** Mantené presionada cualquier tarjeta, arrastrala hacia otra columna o hacia arriba/abajo en la misma columna y soltala; verás el aviso *"Cambio guardado ✓"*.
   - **Con teclado o en celular:** Hacé clic sobre la tarjeta (o presioná `Enter` al enfocarla), elegí la columna de destino en el desplegable **Columna** y pulsá **Guardar**.
5. **Editar o eliminar tarjetas:** Hacé clic sobre cualquier tarjeta para modificar sus datos o presioná **Eliminar** en la esquina inferior izquierda de la ventana.
6. **Buscar y filtrar:** Escribí en **`Buscar tarjetas...`** o seleccioná una opción en **`Todas las prioridades`** para filtrar al instante qué tareas se ven en pantalla.

---

## 6. Ejecución de Pruebas

Para correr la batería de 16 pruebas automáticas de la API REST:

```powershell
cd kanbanlab
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

El detalle completo de los **16 casos automáticos** y los **9 escenarios funcionales en navegador** se encuentra documentado en **[docs/PRUEBAS.md](docs/PRUEBAS.md)**.

---

## 7. Despliegue en la Nube

La aplicación se encuentra desplegada en **PythonAnywhere** y accesible públicamente mediante HTTPS en:
- **[https://valegoro502.pythonanywhere.com/](https://valegoro502.pythonanywhere.com/)**
