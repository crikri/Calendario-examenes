import math
from datetime import date, timedelta, datetime
from datos.repositorio.repositorio_usuarios import obtener_usuario_por_id
from datos.repositorio.repositorio_ramos import obtener_ramo_por_id
from datos.repositorio.repositorio_examenes import (
    crear_examen_bd,
    obtener_examenes_por_usuario,
    obtener_examen_por_id,
    actualizar_examen_bd,
    marcar_examen_completado_bd,
    deshabilitar_examen_bd,
    crear_registro_estudio_bd,
    obtener_registros_por_examen,
    obtener_total_paginas_leidas,
    deshabilitar_registro_estudio_bd,
    actualizar_examen
)


def contar_dias_estudio(fecha_inicio, fecha_limite, estudia_finde=True):
    """Cuenta cuántos días útiles hay entre fecha_inicio y fecha_limite (inclusive)."""
    if fecha_limite < fecha_inicio:
        return 0

    dias_utiles = 0
    cursor = fecha_inicio
    while cursor <= fecha_limite:
        # weekday(): 0=Lunes ... 4=Viernes, 5=Sábado, 6=Domingo
        if estudia_finde or cursor.weekday() < 5:
            dias_utiles += 1
        cursor += timedelta(days=1)

    return dias_utiles


def crear_examen(ramo_id, titulo, fecha_examen, paginas_totales,
                 hora_examen=None, sala_o_nota=None, ponderacion=0.00, dias_margen=1):
    titulo = titulo.strip()
    if not titulo:
        return False, "El título del examen es obligatorio."

    if obtener_ramo_por_id(ramo_id) is None:
        return False, "El ramo seleccionado no existe."

    if int(paginas_totales) <= 0:
        return False, "Las páginas totales deben ser mayores a 0."

    if int(dias_margen) < 0:
        return False, "Los días de margen no pueden ser negativos."

    examen = crear_examen_bd(
        ramo_id=ramo_id,
        titulo=titulo,
        fecha_examen=fecha_examen,
        paginas_totales=int(paginas_totales),
        hora_examen=hora_examen or None,
        sala_o_nota=sala_o_nota.strip() if sala_o_nota else None,
        ponderacion=float(ponderacion or 0),
        dias_margen=int(dias_margen)
    )
    return True, examen


def obtener_panel_examenes_usuario(usuario_id, semestre_id=None):
    """Devuelve los exámenes del usuario (opcionalmente filtrados por semestre)."""
    usuario = obtener_usuario_por_id(usuario_id)
    estudia_finde = usuario.estudia_finde if usuario else True
    hoy = date.today()

    examenes = obtener_examenes_por_usuario(usuario_id)
    if semestre_id is not None:
        examenes = [ex for ex in examenes if ex.ramo.semestre.id == semestre_id]

    resultado = []

    for ex in examenes:
        paginas_leidas = int(obtener_total_paginas_leidas(ex.id))
        paginas_restantes = max(0, ex.paginas_totales - paginas_leidas)
        porcentaje = round((paginas_leidas / ex.paginas_totales)
                           * 100, 1) if ex.paginas_totales > 0 else 0

        fecha_meta = ex.fecha_examen - timedelta(days=ex.dias_margen)
        dias_restantes_totales = (ex.fecha_examen - hoy).days
        dias_estudio = contar_dias_estudio(hoy, fecha_meta, estudia_finde)

        if ex.completado or paginas_restantes == 0:
            paginas_por_dia = 0
            estado = "Completado"
        elif dias_restantes_totales < 0:
            paginas_por_dia = 0
            estado = "Vencido"
        elif dias_estudio <= 0:
            # Ya entró en los días de margen o el examen es hoy: toca estudiar todo lo que falta
            paginas_por_dia = paginas_restantes
            estado = "Urgente"
        else:
            paginas_por_dia = math.ceil(paginas_restantes / dias_estudio)
            estado = "En curso"

        resultado.append({
            "id": ex.id,
            "titulo": ex.titulo,
            "ramo_id": ex.ramo.id,
            "ramo_nombre": ex.ramo.nombre,
            "color_hex": ex.ramo.color_hex,
            "semestre_nombre": ex.ramo.semestre.nombre,
            "fecha_examen": ex.fecha_examen,
            "hora_examen": ex.hora_examen,
            "sala_o_nota": ex.sala_o_nota,
            "ponderacion": float(ex.ponderacion),
            "paginas_totales": ex.paginas_totales,
            "paginas_leidas": paginas_leidas,
            "paginas_restantes": paginas_restantes,
            "porcentaje": min(100.0, porcentaje),
            "dias_margen": ex.dias_margen,
            "dias_restantes": dias_restantes_totales,
            "dias_estudio_utiles": dias_estudio,
            "paginas_por_dia": paginas_por_dia,
            "completado": ex.completado,
            "estado": estado
        })

    return resultado


def editar_examen(examen_id, titulo, fecha_examen, paginas_totales,
                  hora_examen=None, sala_o_nota=None, ponderacion=0.00, dias_margen=1):
    titulo = titulo.strip()
    if not titulo or int(paginas_totales) <= 0:
        return False, "Verifica el título y la cantidad de páginas."

    if obtener_examen_por_id(examen_id) is None:
        return False, "El examen no existe."

    actualizar_examen_bd(
        examen_id=examen_id,
        titulo=titulo,
        fecha_examen=fecha_examen,
        paginas_totales=int(paginas_totales),
        hora_examen=hora_examen or None,
        sala_o_nota=sala_o_nota.strip() if sala_o_nota else None,
        ponderacion=float(ponderacion or 0),
        dias_margen=int(dias_margen)
    )
    return True, "Examen actualizado."


def cambiar_estado_completado(examen_id, completado=True):
    filas = marcar_examen_completado_bd(examen_id, bool(completado))
    return filas > 0


def eliminar_examen(examen_id):
    filas = deshabilitar_examen_bd(examen_id)
    if filas == 0:
        return False, "No se encontró el examen."
    return True, "Examen eliminado."


# --- REGISTROS DE ESTUDIO ---

def registrar_avance_estudio(examen_id, paginas_avanzadas, fecha_estudio=None):
    if int(paginas_avanzadas) <= 0:
        return False, "Debes ingresar al menos 1 página avanzada."

    examen = obtener_examen_por_id(examen_id)
    if examen is None:
        return False, "El examen no existe."

    fecha_reg = fecha_estudio or date.today()
    registro = crear_registro_estudio_bd(
        examen_id=examen_id,
        fecha_estudio=fecha_reg,
        paginas_avanzadas=int(paginas_avanzadas)
    )

    # Si con este avance alcanzó o superó el total, marcar como completado automáticamente
    total_actual = obtener_total_paginas_leidas(examen_id)
    if total_actual >= examen.paginas_totales:
        marcar_examen_completado_bd(examen_id, True)

    return True, registro


def listar_historial_estudio(examen_id):
    return obtener_registros_por_examen(examen_id)


def eliminar_registro_estudio(registro_id):
    filas = deshabilitar_registro_estudio_bd(registro_id)
    return filas > 0


def modificar_examen(
    examen_id,
    ramo_id,
    titulo,
    fecha_examen_str,
    hora_examen_str,
    paginas_totales,
    dias_margen,
    sala_o_nota=None,
    ponderacion=0,
):
    if not obtener_examen_por_id(examen_id):
        raise ValueError("No se encontró la evaluación que intentas editar.")

    titulo = (titulo or "").strip()
    if not titulo:
        raise ValueError("El título de la evaluación no puede estar vacío.")

    try:
        paginas_totales = int(paginas_totales)
        dias_margen = int(dias_margen)
        ponderacion = float(ponderacion) if ponderacion not in (
            None, "") else 0.0
    except ValueError as exc:
        raise ValueError(
            "Revisa que páginas, margen y ponderación sean valores numéricos válidos."
        ) from exc

    if paginas_totales < 1:
        raise ValueError("El total de páginas debe ser al menos 1.")
    if dias_margen < 0:
        raise ValueError("Los días de margen no pueden ser negativos.")

    try:
        fecha_examen = datetime.strptime(fecha_examen_str, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(
            "La fecha del examen no tiene un formato válido.") from exc

    hora_examen = None
    if hora_examen_str:
        try:
            hora_examen = datetime.strptime(
                hora_examen_str[:5], "%H:%M").time()
        except ValueError as exc:
            raise ValueError("La hora del examen no es válida.") from exc

    examen_actualizado = actualizar_examen(
        examen_id=examen_id,
        ramo_id=int(ramo_id),
        titulo=titulo,
        fecha_examen=fecha_examen,
        hora_examen=hora_examen,
        paginas_totales=paginas_totales,
        dias_margen=dias_margen,
        sala_o_nota=(sala_o_nota or "").strip() or None,
        ponderacion=ponderacion,
    )

    paginas_leidas = obtener_total_paginas_leidas(examen_id)
    marcar_examen_completado_bd(
        examen_id, completado=(paginas_leidas >= paginas_totales)
    )

    return examen_actualizado
