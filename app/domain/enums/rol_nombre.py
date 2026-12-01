from enum import Enum


class RolNombre(str, Enum):
    """
    Descripciones de rol (tabla `rol`) con permisos especiales en la API.

    La comparación con `rol.descripcion` no distingue mayúsculas/minúsculas.
    Cualquier otro rol (por ejemplo, Operario) no tiene permisos de gestión.
    """

    ADMINISTRADOR = "Administrador"
    SUPERVISOR = "Supervisor"
    OPERARIO = "Operario"
