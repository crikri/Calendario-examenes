import os
from datetime import datetime
from functools import wraps
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

from datos.conexion import db
from datos.repositorio.repositorio_examenes import obtener_examen_por_id
from negocio.negocio_usuarios import (
    registrar_usuario, autenticar_usuario, obtener_perfil_usuario, cambiar_preferencia_finde
)
from negocio.negocio_semestres import crear_semestre, listar_semestres_usuario
from negocio.negocio_ramos import crear_ramo, listar_ramos_usuario, listar_ramos_semestre
from negocio.negocio_examenes import (
    crear_examen, obtener_panel_examenes_usuario,
    registrar_avance_estudio, cambiar_estado_completado, eliminar_examen, modificar_examen
)

load_dotenv()

app = Flask(__name__)

# --- CONFIGURACIÓN DE SEGURIDAD ---
es_produccion = os.getenv("FLASK_ENV") == "production"
secret_key = os.getenv("SECRET_KEY")

if es_produccion and not secret_key:
    raise RuntimeError(
        "Falta la variable de entorno SECRET_KEY en producción.")

app.secret_key = secret_key or "dev_secret_key_solo_local"

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=es_produccion,
)


# --- GESTIÓN DE CONEXIÓN A BD POR PETICIÓN ---
@app.before_request
def abrir_conexion():
    if db.is_closed():
        db.connect()


@app.teardown_request
def cerrar_conexion(exc):
    if not db.is_closed():
        db.close()


# --- DECORADOR PARA PROTEGER RUTAS PRIVADAS ---
def login_requerido(f):
    @wraps(f)
    def decorada(*args, **kwargs):
        if "usuario_id" not in session:
            flash("Debes iniciar sesión para acceder.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorada


# --- VERIFICACIÓN DE PROPIEDAD (ANTI-IDOR) ---
def examen_pertenece_a_usuario(examen_id, usuario_id):
    examen = obtener_examen_por_id(examen_id)
    if examen is None:
        return False
    return examen.ramo.semestre.usuario_id == usuario_id


def obtener_semestre_seleccionado(semestres):
    if not semestres:
        session.pop("semestre_activo_id", None)
        return None
    ids_validos = {s.id for s in semestres}
    activo_id = session.get("semestre_activo_id")
    if activo_id not in ids_validos:
        activo_id = semestres[-1].id
        session["semestre_activo_id"] = activo_id
    return activo_id


# --- RUTAS PÚBLICAS (LOGIN / REGISTRO) ---
@app.route("/")
def inicio():
    if "usuario_id" in session:
        return redirect(url_for("panel"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if "usuario_id" in session:
        return redirect(url_for("panel"))

    if request.method == "POST":
        correo = request.form.get("correo", "")
        password = request.form.get("password", "")
        ok, resultado = autenticar_usuario(correo, password)
        if ok:
            session["usuario_id"] = resultado.id
            session["usuario_nombre"] = resultado.nombre
            return redirect(url_for("panel"))
        flash(resultado, "error")
    return render_template("login.html")


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if "usuario_id" in session:
        return redirect(url_for("panel"))

    if request.method == "POST":
        nombre = request.form.get("nombre", "")
        correo = request.form.get("correo", "")
        password = request.form.get("password", "")
        estudia_finde = request.form.get("estudia_finde") == "on"

        ok, resultado = registrar_usuario(
            nombre, correo, password, estudia_finde)
        if ok:
            session["usuario_id"] = resultado.id
            session["usuario_nombre"] = resultado.nombre
            flash("Cuenta creada correctamente.", "exito")
            return redirect(url_for("panel"))
        flash(resultado, "error")
    return render_template("registro.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# --- PANEL PRINCIPAL Y ACCIONES ---
@app.route("/panel")
@login_requerido
def panel():
    uid = session["usuario_id"]
    usuario = obtener_perfil_usuario(uid)
    if usuario is None:
        session.clear()
        flash("Tu sesión expiró o el usuario no existe. Inicia sesión nuevamente.", "error")
        return redirect(url_for("login"))

    semestres = listar_semestres_usuario(uid)
    semestre_activo_id = obtener_semestre_seleccionado(semestres)

    if semestre_activo_id:
        ramos = listar_ramos_semestre(semestre_activo_id)
        examenes = obtener_panel_examenes_usuario(uid, semestre_activo_id)
    else:
        ramos = []
        examenes = []

    total_paginas_hoy = sum(ex["paginas_por_dia"] for ex in examenes)

    return render_template(
        "panel.html",
        usuario=usuario,
        semestres=semestres,
        semestre_activo_id=semestre_activo_id,
        ramos=ramos,
        examenes=examenes,
        total_paginas_hoy=total_paginas_hoy
    )


@app.route("/semestres/seleccionar", methods=["POST"])
@login_requerido
def ruta_seleccionar_semestre():
    semestre_id = request.form.get("semestre_id", type=int)
    semestres_usuario = {
        s.id for s in listar_semestres_usuario(session["usuario_id"])}
    if semestre_id in semestres_usuario:
        session["semestre_activo_id"] = semestre_id
    return redirect(url_for("panel"))


@app.route("/semestres/crear", methods=["POST"])
@login_requerido
def ruta_crear_semestre():
    nombre = request.form.get("nombre", "")
    ok, res = crear_semestre(session["usuario_id"], nombre, activo=True)
    if ok:
        session["semestre_activo_id"] = res.id
        flash("Semestre agregado y seleccionado.", "exito")
    else:
        flash(res, "error")
    return redirect(url_for("panel"))


@app.route("/ramos/crear", methods=["POST"])
@login_requerido
def ruta_crear_ramo():
    semestre_id = request.form.get("semestre_id", type=int)
    nombre = request.form.get("nombre", "")
    color_hex = request.form.get("color_hex", "#3b82f6")

    if not semestre_id:
        flash("Primero debes crear y seleccionar un semestre.", "error")
        return redirect(url_for("panel"))

    semestres_usuario = {
        s.id for s in listar_semestres_usuario(session["usuario_id"])}
    if semestre_id not in semestres_usuario:
        flash("No tienes permiso para agregar ramos a ese semestre.", "error")
        return redirect(url_for("panel"))

    ok, msg = crear_ramo(semestre_id, nombre, color_hex)
    flash("Ramo agregado." if ok else msg, "exito" if ok else "error")
    return redirect(url_for("panel"))


@app.route("/examenes/crear", methods=["POST"])
@login_requerido
def ruta_crear_examen():
    ramo_id = request.form.get("ramo_id", type=int)
    titulo = request.form.get("titulo", "")
    fecha_str = request.form.get("fecha_examen", "")
    hora_str = request.form.get("hora_examen") or None
    sala = request.form.get("sala_o_nota") or None
    ponderacion = request.form.get("ponderacion") or 0
    paginas_totales = request.form.get("paginas_totales", 0)
    dias_margen = request.form.get("dias_margen", 1)

    if not ramo_id:
        flash("Primero debes crear y seleccionar un ramo.", "error")
        return redirect(url_for("panel"))

    ramos_usuario = {r.id for r in listar_ramos_usuario(session["usuario_id"])}
    if ramo_id not in ramos_usuario:
        flash("El ramo seleccionado no pertenece a tu cuenta.", "error")
        return redirect(url_for("panel"))

    try:
        fecha_obj = datetime.strptime(fecha_str, "%Y-%m-%d").date()
        hora_obj = datetime.strptime(
            hora_str, "%H:%M").time() if hora_str else None
    except ValueError:
        flash("Formato de fecha u hora inválido.", "error")
        return redirect(url_for("panel"))

    ok, msg = crear_examen(
        ramo_id=ramo_id,
        titulo=titulo,
        fecha_examen=fecha_obj,
        paginas_totales=paginas_totales,
        hora_examen=hora_obj,
        sala_o_nota=sala,
        ponderacion=ponderacion,
        dias_margen=dias_margen
    )
    flash("Examen programado." if ok else msg, "exito" if ok else "error")
    return redirect(url_for("panel"))


@app.route("/examenes/<int:examen_id>/avance", methods=["POST"])
@login_requerido
def ruta_registrar_avance(examen_id):
    if not examen_pertenece_a_usuario(examen_id, session["usuario_id"]):
        flash("No tienes permiso sobre este examen.", "error")
        return redirect(url_for("panel"))

    paginas = request.form.get("paginas_avanzadas", 0)
    ok, msg = registrar_avance_estudio(examen_id, paginas)
    flash("Avance registrado." if ok else msg, "exito" if ok else "error")
    return redirect(url_for("panel"))


@app.route("/examenes/<int:examen_id>/completar", methods=["POST"])
@login_requerido
def ruta_completar_examen(examen_id):
    if not examen_pertenece_a_usuario(examen_id, session["usuario_id"]):
        flash("No tienes permiso sobre este examen.", "error")
        return redirect(url_for("panel"))

    cambiar_estado_completado(examen_id, True)
    flash("Examen marcado como completado.", "exito")
    return redirect(url_for("panel"))


@app.route("/examenes/<int:examen_id>/eliminar", methods=["POST"])
@login_requerido
def ruta_eliminar_examen(examen_id):
    if not examen_pertenece_a_usuario(examen_id, session["usuario_id"]):
        flash("No tienes permiso sobre este examen.", "error")
        return redirect(url_for("panel"))

    ok, msg = eliminar_examen(examen_id)
    flash(msg, "exito" if ok else "error")
    return redirect(url_for("panel"))


@app.route("/preferencias/finde", methods=["POST"])
@login_requerido
def ruta_preferencia_finde():
    estudia_finde = request.form.get("estudia_finde") == "on"
    cambiar_preferencia_finde(session["usuario_id"], estudia_finde)
    flash("Preferencia de estudio actualizada.", "exito")
    return redirect(url_for("panel"))


# --- API JSON PARA FULLCALENDAR ---
@app.route("/api/examenes")
@login_requerido
def api_examenes():
    uid = session["usuario_id"]
    semestres = listar_semestres_usuario(uid)
    semestre_id = obtener_semestre_seleccionado(semestres)

    if not semestre_id:
        return jsonify([])

    examenes = obtener_panel_examenes_usuario(uid, semestre_id)
    eventos = []
    for ex in examenes:
        eventos.append({
            "id": ex["id"],
            "title": f"{ex['ramo_nombre']}: {ex['titulo']} ({ex['paginas_por_dia']} pág/día)",
            "start": ex["fecha_examen"].isoformat(),
            "color": "#6b7280" if ex["completado"] else ex["color_hex"],
            "extendedProps": {
                "sala": ex["sala_o_nota"] or "Sin sala",
                "paginas_restantes": ex["paginas_restantes"],
                "paginas_por_dia": ex["paginas_por_dia"],
                "estado": ex["estado"]
            }
        })
    return jsonify(eventos)


@app.route("/examenes/<int:examen_id>/editar", methods=["POST"])
@login_requerido
def ruta_editar_examen(examen_id):
    uid = session["usuario_id"]

    if not examen_pertenece_a_usuario(examen_id, uid):
        flash("No tienes permiso para editar este examen.", "error")
        return redirect(url_for("panel"))

    ramo_id = request.form.get("ramo_id", type=int)
    ramos_usuario = {r.id for r in listar_ramos_usuario(uid)}
    if ramo_id not in ramos_usuario:
        flash("El ramo seleccionado no pertenece a tu cuenta.", "error")
        return redirect(url_for("panel"))

    try:
        modificar_examen(
            examen_id=examen_id,
            ramo_id=ramo_id,
            titulo=request.form.get("titulo"),
            fecha_examen_str=request.form.get("fecha_examen"),
            hora_examen_str=request.form.get("hora_examen"),
            paginas_totales=request.form.get("paginas_totales"),
            dias_margen=request.form.get("dias_margen", 1),
            sala_o_nota=request.form.get("sala_o_nota"),
            ponderacion=request.form.get("ponderacion", 0),
        )
        flash("Evaluación actualizada. Se recalculó tu meta diaria de estudio.", "exito")
    except ValueError as e:
        flash(str(e), "error")
    except Exception:
        flash("Ocurrió un error al actualizar la evaluación.", "error")

    return redirect(url_for("panel"))


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
