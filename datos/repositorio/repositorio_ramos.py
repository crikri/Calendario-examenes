from datos.modelos import Ramo, Semestre


def crear_ramo_bd(semestre_id, nombre, color_hex="#3b82f6"):
    return Ramo.create(
        semestre=semestre_id,
        nombre=nombre,
        color_hex=color_hex
    )


def obtener_ramos_habilitados():
    return list(Ramo
                .select(Ramo, Semestre)
                .join(Semestre)
                .where((Ramo.habilitado == True) & (Semestre.habilitado == True)))


def obtener_ramos_por_semestre(semestre_id):
    return list(Ramo
                .select()
                .where((Ramo.semestre == semestre_id) & (Ramo.habilitado == True)))


def obtener_ramos_por_usuario(usuario_id):
    return list(Ramo
                .select(Ramo, Semestre)
                .join(Semestre)
                .where(
                    (Semestre.usuario == usuario_id) &
                    (Semestre.habilitado == True) &
                    (Ramo.habilitado == True)
                ))


def obtener_ramo_por_id(ramo_id):
    return (Ramo
            .select()
            .where((Ramo.id == ramo_id) & (Ramo.habilitado == True))
            .first())


def actualizar_ramo_bd(ramo_id, nombre, color_hex):
    return (Ramo
            .update(nombre=nombre, color_hex=color_hex)
            .where((Ramo.id == ramo_id) & (Ramo.habilitado == True))
            .execute())


def deshabilitar_ramo_bd(ramo_id):
    return (Ramo
            .update(habilitado=False)
            .where(Ramo.id == ramo_id)
            .execute())
