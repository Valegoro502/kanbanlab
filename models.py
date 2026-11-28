"""
KanbanLab - Modelos del dominio.

Cada clase representa una entidad del Diagrama de Clases UML
(ver docs/DIAGRAMAS_UML.md) y una tabla de la base de datos.
Se usan "dataclasses" de Python para escribir clases simples sin repetir código.
"""
from dataclasses import asdict, dataclass

PRIORIDADES_VALIDAS = ("baja", "media", "alta")


@dataclass
class Tablero:
    id: int
    nombre: str
    descripcion: str
    fecha_creacion: str

    def to_dict(self):
        """Convierte el objeto en un diccionario listo para enviarse como JSON."""
        return asdict(self)


@dataclass
class Columna:
    id: int
    tablero_id: int
    titulo: str
    orden: int

    def to_dict(self):
        return asdict(self)


@dataclass
class Tarjeta:
    id: int
    columna_id: int
    titulo: str
    descripcion: str
    prioridad: str
    fecha_limite: str | None
    orden: int

    def to_dict(self):
        return asdict(self)
