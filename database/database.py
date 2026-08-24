import sqlite3
from config import DATABASE_PATH


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    from pathlib import Path

    Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)

    connection = get_connection()

    connection.executescript("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        correo TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        rol TEXT NOT NULL CHECK (rol IN ('residente', 'administrador'))
    );

    CREATE TABLE IF NOT EXISTS incidencias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER NOT NULL,
        tipo TEXT NOT NULL,
        descripcion TEXT NOT NULL,
        ubicacion TEXT NOT NULL,
        prioridad TEXT NOT NULL CHECK (prioridad IN ('Urgente', 'Alta', 'Media', 'Baja')),
        estado TEXT NOT NULL CHECK (estado IN ('Pendiente', 'En atención', 'Resuelta', 'Cerrada')),
        fecha TEXT NOT NULL,
        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
    );
    """)

    columnas = {fila[1] for fila in connection.execute("PRAGMA table_info(incidencias)")}
    sql_incidencias = connection.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'incidencias'"
    ).fetchone()[0]
    if "prioridad" in columnas and ("Urgente" not in sql_incidencias or "Cerrada" not in sql_incidencias):
        connection.execute("ALTER TABLE incidencias RENAME TO incidencias_antigua")
        connection.execute("""
            CREATE TABLE incidencias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario_id INTEGER NOT NULL,
                tipo TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                ubicacion TEXT NOT NULL,
                prioridad TEXT NOT NULL CHECK (prioridad IN ('Urgente', 'Alta', 'Media', 'Baja')),
                estado TEXT NOT NULL CHECK (estado IN ('Pendiente', 'En atención', 'Resuelta', 'Cerrada')),
                fecha TEXT NOT NULL,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        """)
        connection.execute("""
            INSERT INTO incidencias (id, usuario_id, tipo, descripcion, ubicacion, prioridad, estado, fecha)
            SELECT id, usuario_id, tipo, descripcion, ubicacion,
                   prioridad, CASE WHEN estado = 'En proceso' THEN 'En atención' ELSE estado END, fecha
            FROM incidencias_antigua
        """)
        connection.execute("DROP TABLE incidencias_antigua")

    connection.executescript("""
        CREATE TABLE IF NOT EXISTS zonas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS conexiones (
            origen_id INTEGER NOT NULL,
            destino_id INTEGER NOT NULL,
            PRIMARY KEY (origen_id, destino_id),
            FOREIGN KEY (origen_id) REFERENCES zonas(id),
            FOREIGN KEY (destino_id) REFERENCES zonas(id)
        );
        CREATE TABLE IF NOT EXISTS historial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incidencia_id INTEGER NOT NULL,
            estado_anterior TEXT,
            estado_nuevo TEXT NOT NULL,
            fecha TEXT NOT NULL,
            FOREIGN KEY (incidencia_id) REFERENCES incidencias(id)
        );
    """)

    zonas = ("Caseta", "Entrada principal", "Torres", "Parqueo", "Área común", "Cuarto de bombas", "Zona de residuos")
    for zona in zonas:
        connection.execute("INSERT OR IGNORE INTO zonas (nombre) VALUES (?)", (zona,))
    conexiones = (
        ("Caseta", "Entrada principal"), ("Caseta", "Parqueo"),
        ("Entrada principal", "Torres"), ("Entrada principal", "Área común"),
        ("Parqueo", "Área común"), ("Área común", "Cuarto de bombas"),
        ("Área común", "Zona de residuos")
    )
    for origen, destino in conexiones:
        connection.execute("""
            INSERT OR IGNORE INTO conexiones (origen_id, destino_id)
            SELECT origen.id, destino.id FROM zonas origen, zonas destino
            WHERE origen.nombre = ? AND destino.nombre = ?
        """, (origen, destino))
        connection.execute("""
            INSERT OR IGNORE INTO conexiones (origen_id, destino_id)
            SELECT destino.id, origen.id FROM zonas origen, zonas destino
            WHERE origen.nombre = ? AND destino.nombre = ?
        """, (origen, destino))

    connection.commit()
    connection.close()
