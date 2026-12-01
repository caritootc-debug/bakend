from datetime import datetime, timezone


def utc_now_naive() -> datetime:
    """
    Obtiene la fecha y hora UTC sin información de zona horaria,
    para almacenarla de forma consistente en MySQL DATETIME.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)
