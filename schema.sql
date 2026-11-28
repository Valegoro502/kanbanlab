-- =====================================================================
-- KanbanLab - Esquema de la base de datos (SQLite)
-- Corresponde al Diagrama Entidad-Relación de docs/DIAGRAMAS_UML.md
-- =====================================================================

CREATE TABLE IF NOT EXISTS tableros (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT      NOT NULL,
    descripcion     TEXT      NOT NULL DEFAULT '',
    fecha_creacion  TIMESTAMP NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS columnas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    tablero_id  INTEGER NOT NULL REFERENCES tableros(id) ON DELETE CASCADE,
    titulo      TEXT    NOT NULL,
    orden       INTEGER NOT NULL DEFAULT 0   -- posición horizontal (0, 1, 2...)
);

CREATE TABLE IF NOT EXISTS tarjetas (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    columna_id    INTEGER NOT NULL REFERENCES columnas(id) ON DELETE CASCADE,
    titulo        TEXT    NOT NULL,
    descripcion   TEXT    NOT NULL DEFAULT '',
    prioridad     TEXT    NOT NULL DEFAULT 'media'
                  CHECK (prioridad IN ('baja', 'media', 'alta')),
    fecha_limite  TEXT,                       -- formato AAAA-MM-DD (opcional)
    orden         INTEGER NOT NULL DEFAULT 0  -- posición vertical dentro de la columna
);

-- Índices para acelerar las búsquedas por clave foránea
CREATE INDEX IF NOT EXISTS idx_columnas_tablero ON columnas(tablero_id);
CREATE INDEX IF NOT EXISTS idx_tarjetas_columna ON tarjetas(columna_id);
