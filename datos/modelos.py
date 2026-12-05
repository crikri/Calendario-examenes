import datetime
from peewee import (
    Model, AutoField, CharField, BooleanField, DateTimeField,
    IntegerField, DateField, TimeField, DecimalField, ForeignKeyField
)
from datos.conexion import db


class BaseModel(Model):
    class Meta:
        database = db


class Usuario(BaseModel):
    id = AutoField()
    nombre = CharField(max_length=100)
    correo = CharField(max_length=150, unique=True)
    password_hash = CharField(max_length=255)
    estudia_finde = BooleanField(default=True)
    habilitado = BooleanField(default=True)
    creado_en = DateTimeField(default=datetime.datetime.now)

    class Meta:
        table_name = "usuarios"


class Semestre(BaseModel):
    id = AutoField()
    usuario = ForeignKeyField(
        Usuario, backref="semestres", column_name="usuario_id")
    nombre = CharField(max_length=50)
    activo = BooleanField(default=True)
    habilitado = BooleanField(default=True)

    class Meta:
        table_name = "semestres"


class Ramo(BaseModel):
    id = AutoField()
    semestre = ForeignKeyField(
        Semestre, backref="ramos", column_name="semestre_id")
    nombre = CharField(max_length=100)
    color_hex = CharField(max_length=7, default="#3b82f6")
    habilitado = BooleanField(default=True)

    class Meta:
        table_name = "ramos"


class Examen(BaseModel):
    id = AutoField()
    ramo = ForeignKeyField(Ramo, backref="examenes", column_name="ramo_id")
    titulo = CharField(max_length=120)
    fecha_examen = DateField()
    hora_examen = TimeField(null=True)
    sala_o_nota = CharField(max_length=150, null=True)
    ponderacion = DecimalField(max_digits=5, decimal_places=2, default=0.00)
    paginas_totales = IntegerField()
    dias_margen = IntegerField(default=1)
    completado = BooleanField(default=False)
    habilitado = BooleanField(default=True)

    class Meta:
        table_name = "examenes"


class RegistroEstudio(BaseModel):
    id = AutoField()
    examen = ForeignKeyField(
        Examen, backref="registros", column_name="examen_id")
    fecha_estudio = DateField()
    paginas_avanzadas = IntegerField()
    habilitado = BooleanField(default=True)

    class Meta:
        table_name = "registros_estudio"
