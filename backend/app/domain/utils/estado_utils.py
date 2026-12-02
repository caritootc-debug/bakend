ESTADO_ACTIVO = "Activo"


def es_estado_activo(estado: str | None) -> bool:
    """Una persona u operario está activo si su `estado` es 'Activo' (sin distinguir mayúsculas)."""
    return (estado or "").strip().lower() == ESTADO_ACTIVO.lower()
