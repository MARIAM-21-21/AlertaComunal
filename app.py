import sqlite3

from flask import Flask, render_template, request, redirect, url_for, session, flash
from database.database import get_connection, init_db
from estructuras.lista_circular import ListaCircular
from estructuras.arbol_bst import ArbolBST
from estructuras.quicksort import quicksort
from estructuras.cola import ColasPorPrioridad
from estructuras.grafo import GrafoZonas
from estructuras.pila import Pila

app = Flask(__name__)
app.secret_key = "alerta-comunal-clave-local"

init_db()


def usuario_actual():
    return session.get("usuario")


def cargar_incidencias():
    connection = get_connection()
    incidencias = connection.execute("""
        SELECT i.*, u.nombre AS usuario_nombre
        FROM incidencias i
        INNER JOIN usuarios u ON u.id = i.usuario_id
        ORDER BY i.id DESC
    """).fetchall()
    connection.close()
    return [dict(row) for row in incidencias]


def aplicar_estructuras(incidencias):
    pendientes = [item for item in incidencias if item["estado"] in ("Pendiente", "En atención")]
    finalizadas = [item for item in incidencias if item["estado"] in ("Resuelta", "Cerrada")]

    # La consulta llega por id ascendente: al reconstruir así, cada cola conserva FIFO.
    colas = ColasPorPrioridad()
    for incidencia in sorted(pendientes, key=lambda item: item["id"]):
        colas.encolar(incidencia)

    # Las estructuras anteriores siguen organizando el bloque histórico/finalizado.
    lista = ListaCircular()
    for incidencia in finalizadas:
        lista.insertar(incidencia)
    arbol = ArbolBST()
    for incidencia in lista.recorrer():
        arbol.insertar(incidencia["id"], incidencia)
    finalizadas = arbol.inorden()
    orden_prioridad = {"Urgente": 1, "Alta": 2, "Media": 3, "Baja": 4}
    finalizadas = quicksort(finalizadas, clave=lambda item: (orden_prioridad[item["prioridad"]], item["id"]))
    return colas.recorrer() + finalizadas


def cargar_historial():
    connection = get_connection()
    registros = connection.execute("""
        SELECT h.*, i.tipo, i.descripcion
        FROM historial h
        INNER JOIN incidencias i ON i.id = h.incidencia_id
        ORDER BY h.id ASC
    """).fetchall()
    connection.close()
    pila = Pila()
    for registro in registros:
        pila.apilar(dict(registro))
    return pila.recorrer()


@app.route("/")
def inicio():
    if usuario_actual():
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form["correo"].strip().lower()
        password = request.form["password"]

        connection = get_connection()
        usuario = connection.execute(
            "SELECT * FROM usuarios WHERE correo = ?",
            (correo,)
        ).fetchone()

        if usuario and usuario["password"] != password:
            connection.close()
            flash("Correo o contraseña incorrectos.", "error")
            return render_template("login.html")

        if not usuario:
            if correo.endswith("@alertacomunal.admin"):
                rol = "administrador"
            elif correo.endswith("@alertacomunal.resid"):
                rol = "residente"
            else:
                connection.close()
                flash("El correo debe terminar en @alertacomunal.admin o @alertacomunal.resid.", "error")
                return render_template("login.html")

            nombre = correo.split("@", 1)[0]
            connection.execute(
                "INSERT INTO usuarios (nombre, correo, password, rol) VALUES (?, ?, ?, ?)",
                (nombre, correo, password, rol)
            )
            connection.commit()
            usuario = connection.execute(
                "SELECT * FROM usuarios WHERE correo = ?",
                (correo,)
            ).fetchone()

        connection.close()

        if usuario:
            session["usuario"] = {
                "id": usuario["id"],
                "nombre": usuario["nombre"],
                "correo": usuario["correo"],
                "rol": usuario["rol"]
            }
            return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form["nombre"].strip()
        correo = request.form["correo"].strip().lower()
        password = request.form["password"]

        if correo.endswith("@alertacomunal.admin"):
            rol = "administrador"
        elif correo.endswith("@alertacomunal.resid"):
            rol = "residente"
        else:
            flash("El correo debe terminar en @alertacomunal.admin o @alertacomunal.resid.", "error")
            return render_template("registro.html")

        if not nombre or not password:
            flash("Completa todos los campos obligatorios.", "error")
            return render_template("registro.html")

        connection = get_connection()
        try:
            connection.execute(
                "INSERT INTO usuarios (nombre, correo, password, rol) VALUES (?, ?, ?, ?)",
                (nombre, correo, password, rol)
            )
            connection.commit()
        except sqlite3.IntegrityError:
            connection.close()
            flash("Ese correo ya está registrado.", "error")
            return render_template("registro.html")
        connection.close()

        flash("Usuario creado. Ya puedes iniciar sesión.", "success")
        return redirect(url_for("login"))

    return render_template("registro.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("inicio"))


@app.route("/dashboard")
def dashboard():
    if not usuario_actual():
        return redirect(url_for("login"))

    connection = get_connection()

    if usuario_actual()["rol"] == "administrador":
        incidencias = connection.execute("""
            SELECT i.*, u.nombre AS usuario_nombre
            FROM incidencias i
            INNER JOIN usuarios u ON u.id = i.usuario_id
        """).fetchall()
    else:
        incidencias = connection.execute("""
            SELECT i.*, u.nombre AS usuario_nombre
            FROM incidencias i
            INNER JOIN usuarios u ON u.id = i.usuario_id
            WHERE i.usuario_id = ?
        """, (usuario_actual()["id"],)).fetchall()

    connection.close()

    incidencias = [dict(incidencia) for incidencia in incidencias]
    incidencias = aplicar_estructuras(incidencias)
    grafo = GrafoZonas()

    return render_template(
        "dashboard.html",
        incidencias=incidencias,
        usuario=usuario_actual(),
        zonas=grafo.ZONAS,
        historial=cargar_historial() if usuario_actual()["rol"] == "administrador" else []
    )


@app.route("/ruta", methods=["POST"])
def calcular_ruta():
    if not usuario_actual():
        return redirect(url_for("login"))

    origen = request.form.get("origen", "")
    destino = request.form.get("destino", "")
    ruta = GrafoZonas().bfs(origen, destino)
    if ruta:
        flash("Ruta BFS: " + " -> ".join(ruta), "success")
    else:
        flash("No existe una ruta entre esas zonas.", "error")
    return redirect(url_for("dashboard"))


@app.route("/incidencias/nueva", methods=["GET", "POST"])
def nueva_incidencia():
    if not usuario_actual():
        return redirect(url_for("login"))

    if request.method == "POST":
        tipo = request.form["tipo"]
        descripcion = request.form["descripcion"].strip()
        ubicacion = request.form["ubicacion"].strip()
        prioridad = request.form["prioridad"]

        if prioridad not in ColasPorPrioridad.PRIORIDADES:
            flash("Selecciona una prioridad válida.", "error")
            return render_template("nueva_incidencia.html")

        if not descripcion or not ubicacion:
            flash("Completa todos los campos obligatorios.", "error")
            return render_template("nueva_incidencia.html")

        from datetime import datetime
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        connection = get_connection()
        connection.execute("""
            INSERT INTO incidencias
            (usuario_id, tipo, descripcion, ubicacion, prioridad, estado, fecha)
            VALUES (?, ?, ?, ?, ?, 'Pendiente', ?)
        """, (
            usuario_actual()["id"], tipo, descripcion, ubicacion, prioridad, fecha
        ))
        connection.commit()
        connection.close()

        flash("La incidencia fue registrada correctamente.", "success")
        return redirect(url_for("dashboard"))

    return render_template("nueva_incidencia.html")


@app.route("/incidencias/<int:incidencia_id>/estado", methods=["POST"])
def actualizar_estado(incidencia_id):
    if not usuario_actual() or usuario_actual()["rol"] != "administrador":
        return redirect(url_for("dashboard"))

    estado = request.form["estado"]

    if estado not in ("Pendiente", "En atención", "Resuelta", "Cerrada"):
        flash("Estado no válido.", "error")
        return redirect(url_for("dashboard"))

    connection = get_connection()
    incidencia = connection.execute(
        "SELECT estado FROM incidencias WHERE id = ?", (incidencia_id,)
    ).fetchone()
    if not incidencia:
        connection.close()
        flash("La incidencia no existe.", "error")
        return redirect(url_for("dashboard"))

    connection.execute("UPDATE incidencias SET estado = ? WHERE id = ?", (estado, incidencia_id))
    from datetime import datetime
    connection.execute(
        "INSERT INTO historial (incidencia_id, estado_anterior, estado_nuevo, fecha) VALUES (?, ?, ?, ?)",
        (incidencia_id, incidencia["estado"], estado, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    connection.commit()
    connection.close()

    flash("Estado de la incidencia actualizado.", "success")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
