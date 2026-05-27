from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
import logging
from app.core.config import settings
from app.core.rate_limiter import limiter
from app.api.auth import router as auth_router
from app.api.operaciones import router as operaciones_router
from app.api.tipo_cambio import router as tipo_cambio_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa y apaga servicios de larga vida de la aplicación."""
    if settings.environment == "production":
        from app.services.scheduler_service import iniciar_scheduler

        iniciar_scheduler()
        logger.info("🚀 Scheduler activado (producción)")
    else:
        logger.info("⏸️ Scheduler desactivado (desarrollo)")

    yield

    if settings.environment == "production":
        from app.services.scheduler_service import detener_scheduler

        detener_scheduler()


app = FastAPI(
    title="CFO Inteligente API",
    description="Sistema Financiero Conexión Consultora",
    version="0.1.0",
    lifespan=lifespan,
)

# Exception handler global: evita exponer tracebacks en respuestas
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Error no capturado: {type(exc).__name__}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Error interno del servidor"}
    )

# Rate limiting: limiter compartido para auth y otros endpoints públicos
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Middleware para manejar headers de proxy (X-Forwarded-Proto, X-Forwarded-For)
# Necesario para que Railway preserve HTTPS en redirects
app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=["*"])

# CORS - lee orígenes desde .env usando pydantic-settings
cors_origins = settings.cors_origins.split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
from app.core.security_headers import SecurityHeadersMiddleware
app.add_middleware(SecurityHeadersMiddleware)

# Incluir routers
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(operaciones_router, prefix="/api/operaciones", tags=["operaciones"])
app.include_router(tipo_cambio_router, prefix="/api/tipo-cambio", tags=["tipo_cambio"])

@app.get("/")
def read_root():
    return {"message": "CFO Inteligente API", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "environment": settings.environment}
from app.api.cfo_ai import router as cfo_router
app.include_router(cfo_router, prefix="/api/cfo", tags=["cfo"])

from app.api.cfo_streaming import router as cfo_streaming_router
app.include_router(cfo_streaming_router, prefix="/api/cfo", tags=["cfo-streaming"])

from app.api.chat_export import router as chat_export_router
app.include_router(chat_export_router, prefix="/api/cfo", tags=["cfo-export"])

from app.api.frases_motivacionales import router as frases_router
app.include_router(frases_router)

from app.api.catalogos import router as catalogos_router
app.include_router(catalogos_router, prefix="/api/catalogos", tags=["catalogos"])

from app.api.metricas import router as metricas_router
app.include_router(metricas_router, prefix="/api/metricas", tags=["metricas"])

from app.api.soporte_ai import router as soporte_router
app.include_router(soporte_router)

from app.api.indicadores import router as indicadores_router
app.include_router(indicadores_router)

from app.api.expedientes import router as expedientes_router
app.include_router(expedientes_router)

from app.api.casos import router as casos_router
app.include_router(casos_router)
from app.api.contratos import router as contratos_router
app.include_router(contratos_router)
from app.api import jurisprudencia
app.include_router(jurisprudencia.router, prefix="/api/jurisprudencia", tags=["jurisprudencia"])

from app.api.normativa import router as normativa_router
app.include_router(normativa_router, prefix="/api/normativa", tags=["normativa"])

from app.api.urcdp import router as urcdp_router
app.include_router(urcdp_router, prefix="/api/urcdp", tags=["urcdp"])

from app.api.ala import router as ala_router
app.include_router(ala_router, prefix="/api/ala", tags=["ALA - Anti Lavado"])

from app.api.contable import router as contable_router
app.include_router(contable_router, prefix="/api/contable", tags=["Contable"])

from app.api.tramites_dgr import router as tramites_dgr_router
app.include_router(tramites_dgr_router, prefix="/api/tramites-dgr", tags=["tramites-dgr"])

from app.api.rag import router as rag_router
app.include_router(rag_router, prefix="/api/rag", tags=["RAG Jurídico"])
