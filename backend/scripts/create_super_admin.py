"""
Crea el administrador inicial de NOVARO'S.

Este script se ejecuta desde la terminal local:

    python -m scripts.create_super_admin

No existe un endpoint público para crear este usuario. Además del administrador,
el script deja creados (si no existen) los roles base Administrador, Supervisor y
Operario, y el tipo de documento que se indique.

Si ya existe una persona con rol Administrador, el script no crea otra.
"""

from getpass import getpass

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.security import MIN_PASSWORD_LENGTH, hash_password
from app.domain.enums.rol_nombre import RolNombre
from app.domain.utils.estado_utils import ESTADO_ACTIVO
from app.infrastructure.database.session import SessionLocal
from app.models.personas import Personas
from app.models.rol import Rol
from app.models.tipo_documento import TipoDocumento


def solicitar_datos() -> dict:
    """Solicita los datos iniciales del administrador."""

    print("\n=== CREACIÓN DEL ADMINISTRADOR INICIAL ===\n")

    tipo_documento = input("Tipo de documento (código, por ejemplo CC): ").strip().upper()
    documento = input("Número de documento: ").strip()
    nombres = input("Nombres: ").strip()
    apellidos = input("Apellidos: ").strip()
    nombre_usuario = input("Nombre de usuario: ").strip()
    correo = input("Correo electrónico: ").strip().lower()

    if not tipo_documento or len(tipo_documento) > 10:
        raise ValueError("El tipo de documento es obligatorio (máximo 10 caracteres).")

    if not documento or len(documento) > 20:
        raise ValueError("El documento es obligatorio (máximo 20 caracteres).")

    if not nombres or not apellidos:
        raise ValueError("Los nombres y apellidos son obligatorios.")

    if not nombre_usuario or len(nombre_usuario) > 50:
        raise ValueError("El nombre de usuario es obligatorio (máximo 50 caracteres).")

    if "@" not in correo or "." not in correo.split("@")[-1]:
        raise ValueError("Debes ingresar un correo electrónico válido.")

    password = getpass(f"Crea una contraseña (mínimo {MIN_PASSWORD_LENGTH} caracteres): ")
    confirmation = getpass("Confirma la contraseña: ")

    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres."
        )

    if password != confirmation:
        raise ValueError("Las contraseñas no coinciden.")

    return {
        "tipo_documento": tipo_documento,
        "documento": documento,
        "nombres": nombres,
        "apellidos": apellidos,
        "nombre_usuario": nombre_usuario,
        "correo": correo,
        "password": password,
    }


def obtener_o_crear_rol(db, descripcion: str) -> Rol:
    """Devuelve el rol con esa descripción; lo crea si no existe."""

    rol = db.scalar(select(Rol).where(func.lower(Rol.descripcion) == descripcion.lower()))

    if rol is None:
        rol = Rol(descripcion=descripcion)
        db.add(rol)
        db.flush()  # asigna el id sin confirmar la transacción

    return rol


def crear_super_admin() -> None:
    """Crea el administrador inicial si todavía no existe."""

    db = SessionLocal()

    try:
        # 1. Asegurar los roles base.
        rol_admin = obtener_o_crear_rol(db, RolNombre.ADMINISTRADOR.value)
        obtener_o_crear_rol(db, RolNombre.SUPERVISOR.value)
        obtener_o_crear_rol(db, RolNombre.OPERARIO.value)

        # 2. Comprobar si ya existe un administrador.
        existing_admin = db.scalar(select(Personas).where(Personas.id_rol == rol_admin.id))

        if existing_admin:
            db.commit()  # conserva los roles base creados
            print(
                "\nNo se creó otro administrador."
                "\nYa existe uno registrado en NOVARO'S."
            )
            return

        # 3. Solicitar los datos.
        datos = solicitar_datos()

        # 4. Comprobar que el documento y el usuario no estén registrados.
        if db.get(Personas, datos["documento"]) is not None:
            raise ValueError("Ese documento ya está registrado.")

        existing_user = db.scalar(
            select(Personas).where(Personas.nombre_usuario == datos["nombre_usuario"])
        )

        if existing_user:
            raise ValueError("Ese nombre de usuario ya está registrado.")

        # 5. Asegurar el tipo de documento.
        if db.get(TipoDocumento, datos["tipo_documento"]) is None:
            db.add(
                TipoDocumento(
                    id=datos["tipo_documento"],
                    nombre_tipo=datos["tipo_documento"],
                )
            )
            db.flush()

        # 6. Convertir la contraseña en un hash Argon2id (se guarda como bytes UTF-8).
        password_hash = hash_password(datos["password"]).encode("utf-8")

        # 7. Crear la persona con el rol Administrador.
        administrador = Personas(
            id=datos["documento"],
            nombres=datos["nombres"],
            apellidos=datos["apellidos"],
            estado=ESTADO_ACTIVO,
            id_rol=rol_admin.id,
            nombre_usuario=datos["nombre_usuario"],
            contrasena=password_hash,
            id_tipo_documento=datos["tipo_documento"],
            correo=datos["correo"],
        )

        # 8. Guardar en MySQL.
        db.add(administrador)
        db.commit()
        db.refresh(administrador)

        print("\nAdministrador creado correctamente.")
        print(f"Documento: {administrador.id}")
        print(f"Usuario: {administrador.nombre_usuario}")
        print(f"Correo: {administrador.correo}")
        print("La contraseña se almacenó mediante Argon2id.")

    except IntegrityError:
        db.rollback()
        print(
            "\nNo se pudo crear el administrador."
            "\nLa base de datos rechazó el registro por una restricción de integridad."
        )

    except (ValueError, SQLAlchemyError) as error:
        db.rollback()
        print(f"\nNo se pudo completar la operación: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    crear_super_admin()
