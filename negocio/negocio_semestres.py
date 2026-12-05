from datos.repositorio.repositorio_semestres import (
    crear_semestre_bd,
    obtener_semestres_por_usuario,
    obtener_semestre_por_id,
    actualizar_semestre_bd,
    deshabilitar_semestre_bd
)


def crear_semestre(usuario_id, nombre, activo=True):
    nombre = nombre.strip()
    if not nombre:
        return False, "El nombre del semestre no puede estar vacío."

    semestre = crear_semestre_bd(
        usuario_id=usuario_id, nombre=nombre, activo=bool(activo))
    return True, semestre


def listar_semestres_usuario(usuario_id):
    return obtener_semestres_por_usuario(usuario_id)


def editar_semestre(semestre_id, nombre, activo):
    nombre = nombre.strip()
    if not nombre:
        return False, "El nombre del semestre no puede estar vacío."

    if obtener_semestre_por_id(semestre_id) is None:
        return False, "El semestre no existe."

    actualizar_semestre_bd(semestre_id, nombre, bool(activo))
    return True, "Semestre actualizado correctamente."


def eliminar_semestre(semestre_id):
    filas = deshabilitar_semestre_bd(semestre_id)
    if filas == 0:
        return False, "No se encontró el semestre a eliminar."
    return True, "Semestre eliminado."
