from peewee import fn
from datos.modelos import Examen, Ramo, Semestre, RegistroEstudio


# --- EXAMENES ---

def crear_examen_bd(ramo_id, titulo, fecha_examen, paginas_totales,
                    hora_examen=None, sala_o_nota=None, ponderacion=0.00, dias_margen=1):
    return Examen.create(
        ramo=ramo_id,
        titulo=titulo,
        fecha_examen=fecha_examen,
        hora_examen=hora_examen,
        sala_o_nota=sala_o_nota,
        ponderacion=ponderacion,
        paginas_totales=paginas_totales,
        dias_margen=dias_margen
    )


def obtener_examenes_habilitados():
    return list(Examen
                .select(Examen, Ramo, Semestre)
                .join(Ramo)
                .join(Semestre)
                .where(
                    (Examen.habilitado == True) &
                    (Ramo.habilitado == True) &
                    (Semestre.habilitado == True)
                )
                .order_by(Examen.fecha_examen.asc()))


def obtener_examenes_por_usuario(usuario_id):
    return list(Examen
                .select(Examen, Ramo, Semestre)
                .join(Ramo)
                .join(Semestre)
                .where(
                    (Semestre.usuario == usuario_id) &
                    (Semestre.habilitado == True) &
                    (Ramo.habilitado == True) &
                    (Examen.habilitado == True)
                )
                .order_by(Examen.fecha_examen.asc()))


def obtener_examenes_por_ramo(ramo_id):
    return list(Examen
                .select()
                .where((Examen.ramo == ramo_id) & (Examen.habilitado == True))
                .order_by(Examen.fecha_examen.asc()))


def obtener_examen_por_id(examen_id):
    return (Examen
            .select()
            .where((Examen.id == examen_id) & (Examen.habilitado == True))
            .first())


def actualizar_examen_bd(examen_id, titulo, fecha_examen, paginas_totales,
                         hora_examen=None, sala_o_nota=None, ponderacion=0.00, dias_margen=1):
    return (Examen
            .update(
                titulo=titulo,
                fecha_examen=fecha_examen,
                hora_examen=hora_examen,
                sala_o_nota=sala_o_nota,
                ponderacion=ponderacion,
                paginas_totales=paginas_totales,
                dias_margen=dias_margen
            )
            .where((Examen.id == examen_id) & (Examen.habilitado == True))
            .execute())


def marcar_examen_completado_bd(examen_id, completado=True):
    return (Examen
            .update(completado=completado)
            .where((Examen.id == examen_id) & (Examen.habilitado == True))
            .execute())


def deshabilitar_examen_bd(examen_id):
    return (Examen
            .update(habilitado=False)
            .where(Examen.id == examen_id)
            .execute())


# --- REGISTROS DE ESTUDIO ---

def crear_registro_estudio_bd(examen_id, fecha_estudio, paginas_avanzadas):
    return RegistroEstudio.create(
        examen=examen_id,
        fecha_estudio=fecha_estudio,
        paginas_avanzadas=paginas_avanzadas
    )


def obtener_registros_por_examen(examen_id):
    return list(RegistroEstudio
                .select()
                .where((RegistroEstudio.examen == examen_id) & (RegistroEstudio.habilitado == True))
                .order_by(RegistroEstudio.fecha_estudio.desc()))


def obtener_total_paginas_leidas(examen_id):
    total = (RegistroEstudio
             .select(fn.SUM(RegistroEstudio.paginas_avanzadas))
             .where((RegistroEstudio.examen == examen_id) & (RegistroEstudio.habilitado == True))
             .scalar())
    return total or 0


def deshabilitar_registro_estudio_bd(registro_id):
    return (RegistroEstudio
            .update(habilitado=False)
            .where(RegistroEstudio.id == registro_id)
            .execute())


def actualizar_examen(
    examen_id,
    ramo_id,
    titulo,
    fecha_examen,
    hora_examen,
    paginas_totales,
    dias_margen,
    sala_o_nota=None,
    ponderacion=0.0,
):
    examen = Examen.get_or_none(
        (Examen.id == examen_id) & (Examen.habilitado == True)
    )
    if not examen:
        return None

    examen.ramo = ramo_id
    examen.titulo = titulo
    examen.fecha_examen = fecha_examen
    examen.hora_examen = hora_examen
    examen.paginas_totales = paginas_totales
    examen.dias_margen = dias_margen
    examen.sala_o_nota = sala_o_nota
    examen.ponderacion = ponderacion
    examen.save()
    return examen
