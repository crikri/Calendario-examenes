import bcrypt
from datos.repositorio.repositorio_usuarios import (
    crear_usuario_bd,
    obtener_usuario_por_correo,
    obtener_usuario_por_id,
    actualizar_preferencia_finde_bd
)


def registrar_usuario(nombre, correo, password_plana, estudia_finde=True):
    nombre = nombre.strip()
    correo = correo.strip().lower()

    if not nombre or not correo or not password_plana:
        return False, "Todos los campos son obligatorios."

    if len(password_plana) < 6:
        return False, "La contraseña debe tener al menos 6 caracteres."

    if obtener_usuario_por_correo(correo) is not None:
        return False, "Ya existe una cuenta registrada con ese correo."

    # Encriptar contraseña con bcrypt (genera salt automático)
    salt = bcrypt.gensalt()
    password_hash = bcrypt.hashpw(
        password_plana.encode("utf-8"), salt).decode("utf-8")

    nuevo_usuario = crear_usuario_bd(
        nombre=nombre,
        correo=correo,
        password_hash=password_hash,
        estudia_finde=estudia_finde
    )
    return True, nuevo_usuario


def autenticar_usuario(correo, password_plana):
    correo = correo.strip().lower()
    usuario = obtener_usuario_por_correo(correo)

    if usuario is None:
        return False, "Correo o contraseña incorrectos."

    coincide = bcrypt.checkpw(
        password_plana.encode("utf-8"),
        usuario.password_hash.encode("utf-8")
    )

    if not coincide:
        return False, "Correo o contraseña incorrectos."

    return True, usuario


def obtener_perfil_usuario(usuario_id):
    return obtener_usuario_por_id(usuario_id)


def cambiar_preferencia_finde(usuario_id, estudia_finde):
    filas = actualizar_preferencia_finde_bd(usuario_id, bool(estudia_finde))
    return filas > 0
