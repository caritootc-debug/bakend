from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.dias_libres import router as dias_libres_router
from app.api.v1.empresa_contratante import router as empresa_contratante_router
from app.api.v1.horarios import router as horarios_router
from app.api.v1.lote_produccion import router as lote_produccion_router
from app.api.v1.maquina import router as maquina_router
from app.api.v1.modulo import router as modulo_router
from app.api.v1.operacion import router as operacion_router
from app.api.v1.operario import router as operario_router
from app.api.v1.personas import router as personas_router
from app.api.v1.produccion import router as produccion_router
from app.api.v1.referencia_pantalon import router as referencia_pantalon_router
from app.api.v1.rol import router as rol_router
from app.api.v1.tareas import router as tareas_router
from app.api.v1.tiempo import router as tiempo_router
from app.api.v1.tipo_documento import router as tipo_documento_router

api_router = APIRouter()

# Autenticación (único router público: /auth/login)
api_router.include_router(auth_router)

# E-06 Usuarios, Roles y Seguridad
api_router.include_router(rol_router)
api_router.include_router(tipo_documento_router)
api_router.include_router(personas_router)
api_router.include_router(operario_router)

# E-04 Producción y Pagos (RF-04.1)
api_router.include_router(produccion_router)

# E-01 Control de Asistencia
api_router.include_router(tiempo_router)

# E-07 Gestión de Horarios
api_router.include_router(horarios_router)
api_router.include_router(dias_libres_router)

# E-03 Gestión de Tareas
api_router.include_router(tareas_router)

# Catálogos operativos
api_router.include_router(empresa_contratante_router)
api_router.include_router(referencia_pantalon_router)
api_router.include_router(lote_produccion_router)
api_router.include_router(modulo_router)
api_router.include_router(maquina_router)
api_router.include_router(operacion_router)

# En las siguientes fases: pagos (RF-04.3), producción propia (RF-04.2), reportes (E-08).
