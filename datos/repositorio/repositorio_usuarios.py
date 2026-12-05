from datos.modelos import Usuario


def crear_usuario_bd(nombre, correo, password_hash, estudia_finde=True):
    return Usuario.create(
        nombre=nombre,
        correo=correo,
        password_hash=password_hash,
        estudia_finde=estudia_finde
    )


def obtener_usuarios_habilitados():
    return list(Usuario
                .select()
                .where(Usuario.habilitado == True))


def obtener_usuario_por_correo(correo):
    return (Usuario
            .select()
            .where((Usuario.correo == correo) & (Usuario.habilitado == True))
            .first())


def obtener_usuario_por_id(usuario_id):
    return (Usuario
            .select()
            .where((Usuario.id == usuario_id) & (Usuario.habilitado == True))
            .first())


def actualizar_preferencia_finde_bd(usuario_id, estudia_finde):
    return (Usuario
            .update(estudia_finde=estudia_finde)
            .where((Usuario.id == usuario_id) & (Usuario.habilitado == True))
            .execute())


def deshabilitar_usuario_bd(usuario_id):
    return (Usuario
            .update(habilitado=False)
            .where(Usuario.id == usuario_id)
            .execute())
