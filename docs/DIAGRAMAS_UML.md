# Diseño de Software y Modelado UML — KanbanLab

Documento técnico de diseño de **KanbanLab**, correspondiente al requisito de modelado de software de *Prácticas de Laboratorio (Tecnicatura en Programación de Computadoras - UB)*.

---

## 1. Diagrama de Casos de Uso

```mermaid
flowchart LR
    U["Usuario"]

    subgraph Sistema["Sistema Web KanbanLab"]
        CU01(["CU-01: Gestionar Tableros - Crear, Listar, Editar, Eliminar"])
        CU02(["CU-02: Gestionar Columnas - Crear, Renombrar, Eliminar"])
        CU03(["CU-03: Gestionar Tarjetas - Crear, Editar, Eliminar"])
        CU04(["CU-04: Mover y Reordenar Tarjetas con Drag and Drop"])
        CU05(["CU-05: Filtrar Tarjetas por Texto o Prioridad"])
        CU06(["Inicializar 3 Columnas Base"])
    end

    U --> CU01
    U --> CU02
    U --> CU03
    U --> CU04
    U --> CU05
    CU01 -.->|"include"| CU06
```

---

## 2. Arquitectura en 3 Capas (Componentes)

```mermaid
flowchart LR
    subgraph Cliente["Capa de Presentacion - Navegador"]
        HTML["index.html - Estructura y Modales"]
        CSS["styles.css - Diseno Visual Responsive"]
        JS["app.js - Eventos DOM, Drag and Drop y Fetch"]
    end

    subgraph Servidor["Capa de Negocio - Python Flask"]
        API["app.py - Controladores API REST"]
        MOD["models.py - Clases Tablero, Columna y Tarjeta"]
        DAO["database.py - Gestor de Acceso a Datos SQL"]
    end

    subgraph Datos["Capa de Persistencia - Base de Datos"]
        DB[("Base de Datos Relacional SQLite")]
    end

    HTML --- CSS
    HTML --- JS
    JS <-->|"HTTP JSON"| API
    API --> MOD
    API --> DAO
    DAO <-->|"Consultas SQL"| DB
```

---

## 3. Diagrama de Clases UML

```mermaid
classDiagram
    class Tablero {
        +int id
        +string nombre
        +string descripcion
        +string fecha_creacion
        +to_dict() dict
    }

    class Columna {
        +int id
        +int tablero_id
        +string titulo
        +int orden
        +to_dict() dict
    }

    class Tarjeta {
        +int id
        +int columna_id
        +string titulo
        +string descripcion
        +string prioridad
        +string fecha_limite
        +int orden
        +to_dict() dict
    }

    class GestorBaseDatos {
        +string db_url
        +inicializar_bd() void
        +listar_tableros() list
        +obtener_tablero_completo(int tablero_id) dict
        +crear_tablero(string nombre, string descripcion) Tablero
        +actualizar_tablero(int tablero_id, string nombre, string descripcion) Tablero
        +eliminar_tablero(int tablero_id) bool
        +crear_columna(int tablero_id, string titulo) Columna
        +actualizar_columna(int columna_id, string titulo) Columna
        +eliminar_columna(int columna_id) bool
        +crear_tarjeta(int columna_id, dict datos) Tarjeta
        +actualizar_tarjeta(int tarjeta_id, dict datos) Tarjeta
        +mover_tarjeta(int tarjeta_id, int nueva_columna_id, int nuevo_orden) Tarjeta
        +eliminar_tarjeta(int tarjeta_id) bool
        +cargar_datos_ejemplo() void
    }

    Tablero "1" *-- "0..*" Columna : contiene
    Columna "1" *-- "0..*" Tarjeta : agrupa
    GestorBaseDatos ..> Tablero : instancia
    GestorBaseDatos ..> Columna : instancia
    GestorBaseDatos ..> Tarjeta : instancia
```

---

## 4. Diagrama Entidad-Relación (DER — 3ra Forma Normal)

```mermaid
erDiagram
    TABLEROS ||--o{ COLUMNAS : "posee (ON DELETE CASCADE)"
    COLUMNAS ||--o{ TARJETAS : "contiene (ON DELETE CASCADE)"

    TABLEROS {
        INTEGER id PK "Autoincremental"
        TEXT nombre "Obligatorio"
        TEXT descripcion "Opcional"
        TIMESTAMP fecha_creacion "Por defecto fecha actual"
    }

    COLUMNAS {
        INTEGER id PK "Autoincremental"
        INTEGER tablero_id FK "Ref a TABLEROS.id"
        TEXT titulo "Ej Pendiente, En Progreso, Completado"
        INTEGER orden "Posicion horizontal 0, 1, 2..."
    }

    TARJETAS {
        INTEGER id PK "Autoincremental"
        INTEGER columna_id FK "Ref a COLUMNAS.id"
        TEXT titulo "Obligatorio"
        TEXT descripcion "Detalle opcional"
        TEXT prioridad "baja, media o alta"
        TEXT fecha_limite "YYYY-MM-DD opcional"
        INTEGER orden "Posicion vertical dentro de la columna"
    }
```

---

## 5. Diagrama de Secuencia: Movimiento de Tarjeta (*Drag & Drop*)

```mermaid
sequenceDiagram
    actor U as Usuario
    participant FE as Frontend JS
    participant API as Backend Flask
    participant DAO as GestorBaseDatos
    participant DB as Base de Datos SQL

    U->>FE: Arrastra tarjeta y la suelta en otra columna (evento drop)
    FE->>FE: Actualiza posicion en el DOM y calcula nueva_columna_id y nuevo_orden
    FE->>API: PATCH /api/tarjetas/{id}/mover {columna_id, orden}
    API->>DAO: mover_tarjeta(id, columna_id, orden)
    DAO->>DB: UPDATE tarjetas SET orden = ... (reacomoda posiciones)
    DAO->>DB: UPDATE tarjetas SET columna_id = ?, orden = ? WHERE id = ?
    DB-->>DAO: Transaccion confirmada (COMMIT)
    DAO-->>API: Objeto Tarjeta actualizado
    API-->>FE: HTTP 200 OK (JSON con tarjeta actualizada)
    FE-->>U: Muestra indicador visual de cambio guardado
```

---

## 6. Diagrama de Estados: Ciclo de Vida de una Tarjeta

```mermaid
stateDiagram-v2
    state "Pendiente" as Pendiente
    state "En Progreso" as EnProgreso
    state "Completado" as Completado

    [*] --> Pendiente : Crear nueva tarjeta
    Pendiente --> EnProgreso : Arrastrar a En Progreso
    EnProgreso --> Pendiente : Devolver a Pendiente
    EnProgreso --> Completado : Arrastrar a Completado
    Completado --> EnProgreso : Reabrir tarea
    Pendiente --> [*] : Eliminar tarjeta
    EnProgreso --> [*] : Eliminar tarjeta
    Completado --> [*] : Eliminar tarjeta
```

---

## 7. Endpoints de la API REST

| Método HTTP | Ruta (Endpoint) | Acción | Respuesta |
| :---: | :--- | :--- | :---: |
| `GET` | `/api/tableros` | Lista todos los tableros disponibles | `200 OK` |
| `POST` | `/api/tableros` | Crea un tablero nuevo + sus 3 columnas iniciales | `201 Created` |
| `GET` | `/api/tableros/<id>` | Obtiene un tablero con todas sus columnas y tarjetas ordenadas | `200 OK` |
| `PUT` | `/api/tableros/<id>` | Renombra o edita la descripción de un tablero | `200 OK` |
| `DELETE` | `/api/tableros/<id>` | Elimina un tablero y su contenido en cascada | `200 OK` |
| `POST` | `/api/tableros/<id>/columnas` | Agrega una nueva columna personalizada al final del tablero | `201 Created` |
| `PUT` | `/api/columnas/<id>` | Cambia el título de una columna | `200 OK` |
| `DELETE` | `/api/columnas/<id>` | Elimina una columna y sus tarjetas | `200 OK` |
| `POST` | `/api/columnas/<id>/tarjetas` | Crea una tarjeta nueva dentro de la columna indicada | `201 Created` |
| `PUT` | `/api/tarjetas/<id>` | Edita título, descripción, prioridad o fecha límite de una tarjeta | `200 OK` |
| `PATCH` | `/api/tarjetas/<id>/mover` | Cambia una tarjeta de columna y/o actualiza su orden vertical | `200 OK` |
| `DELETE` | `/api/tarjetas/<id>` | Elimina una tarjeta definitivamente | `200 OK` |
