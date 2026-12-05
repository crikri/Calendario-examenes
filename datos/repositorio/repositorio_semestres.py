from datos.modelos import Semestre


def crear_semestre_bd(usuario_id, nombre, activo=True):
    return Semestre.create(
        usuario=usuario_id,
        nombre=nombre,
        activo=activo
    )


def obtener_semestres_habilitados():
    return list(Semestre
                .select()
                .where(Semestre.habilitado == True))


def obtener_semestres_por_usuario(usuario_id):
    return list(Semestre
                .select()
                .where((Semestre.usuario == usuario_id) & (Semestre.habilitado == True)))


def obtener_semestre_por_id(semestre_id):
    return (Semestre
            .select()
            .where((Semestre.id == semestre_id) & (Semestre.habilitado == True))
            .first())


def actualizar_semestre_bd(semestre_id, nombre, activo):
    return (Semestre
            .update(nombre=nombre, activo=activo)
            .where((Semestre.id == semestre_id) & (Semestre.habilitado == True))
            .execute())


def deshabilitar_semestre_bd(semestre_id):
    return (Semestre
            .update(habilitado=False, activo=False)
            .where(Semestre.id == semestre_id)
            .execute())
