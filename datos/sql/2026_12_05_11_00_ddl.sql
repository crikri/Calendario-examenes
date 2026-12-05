create database if not exists calendario_examenes
character set utf8mb4 collate utf8mb4_unicode_ci;

use calendario_examenes;

create table usuarios (
    id int auto_increment,
    nombre varchar(100) not null,
    correo varchar(150) not null,
    password_hash varchar(255) not null,
    estudia_finde boolean not null default 1,
    habilitado boolean not null default 1,
    creado_en timestamp not null default current_timestamp,

    constraint pk_usuarios primary key (id),
    constraint uq_usuarios_correo unique (correo)
) comment = 'Tabla de usuarios registrados y sus preferencias de estudio';

create table semestres (
    id int auto_increment,
    usuario_id int not null,
    nombre varchar(50) not null,
    activo boolean not null default 1,
    habilitado boolean not null default 1,

    constraint pk_semestres primary key (id),
    constraint fk_semestres_usuarios foreign key (usuario_id)
        references usuarios (id)
) comment = 'Tabla de semestres academicos por usuario';

create table ramos (
    id int auto_increment,
    semestre_id int not null,
    nombre varchar(100) not null,
    color_hex varchar(7) not null default '#3b82f6',
    habilitado boolean not null default 1,

    constraint pk_ramos primary key (id),
    constraint fk_ramos_semestres foreign key (semestre_id)
        references semestres (id)
) comment = 'Tabla de ramos o asignaturas asociadas a un semestre';

create table examenes (
    id int auto_increment,
    ramo_id int not null,
    titulo varchar(120) not null,
    fecha_examen date not null,
    hora_examen time null,
    sala_o_nota varchar(150) null,
    ponderacion decimal(5,2) not null default 0.00,
    paginas_totales int not null,
    dias_margen int not null default 1,
    completado boolean not null default 0,
    habilitado boolean not null default 1,

    constraint pk_examenes primary key (id),
    constraint fk_examenes_ramos foreign key (ramo_id)
        references ramos (id)
) comment = 'Tabla de evaluaciones, fechas y carga de paginas por ramo';

create table registros_estudio (
    id int auto_increment,
    examen_id int not null,
    fecha_estudio date not null,
    paginas_avanzadas int not null,
    habilitado boolean not null default 1,

    constraint pk_registros_estudio primary key (id),
    constraint fk_registros_estudio_examenes foreign key (examen_id)
        references examenes (id)
) comment = 'Tabla de historial diario de paginas estudiadas por examen';