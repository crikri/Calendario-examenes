from datos.repositorio.repositorio_semestres import obtener_semestre_por_id
from datos.repositorio.repositorio_ramos import (
    crear_ramo_bd,
    obtener_ramos_por_semestre,
    obtener_ramos_por_usuario,
    obtener_ramo_por_id,
    actualizar_ramo_bd,
    deshabilitar_ramo_bd
)


def crear_ramo(semestre_id, nombre, color_hex="#3b82f6"):
    nombre = nombre.strip()
    color_hex = color_hex.strip() or "#3b82f6"

    if not nombre:
        return False, "El nombre del ramo es obligatorio."

    if obtener_semestre_por_id(semestre_id) is None:
        return False, "El semestre seleccionado no es válido."

    if not color_hex.startswith("#") or len(color_hex) != 7:
        color_hex = "#3b82f6"

    ramo = crear_ramo_bd(semestre_id=semestre_id,
                         nombre=nombre, color_hex=color_hex)
    return True, ramo


def listar_ramos_semestre(semestre_id):
    return obtener_ramos_por_semestre(semestre_id)


def listar_ramos_usuario(usuario_id):
    return obtener_ramos_por_usuario(usuario_id)


def editar_ramo(ramo_id, nombre, color_hex):
    nombre = nombre.strip()
    if not nombre:
        return False, "El nombre del ramo es obligatorio."

    if obtener_ramo_por_id(ramo_id) is None:
        return False, "El ramo no existe."

    if not color_hex.startswith("#") or len(color_hex) != 7:
        color_hex = "#3b82f6"

    actualizar_ramo_bd(ramo_id, nombre, color_hex)
    return True, "Ramo actualizado correctamente."


def eliminar_ramo(ramo_id):
    filas = deshabilitar_ramo_bd(ramo_id)
    if filas == 0:
        return False, "No se encontró el ramo a eliminar."
    return True, "Ramo eliminado."
