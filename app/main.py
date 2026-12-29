
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.exception_handlers import register_exception_handlers
from app.core.rate_limiter import limiter

from app.modules.clients.router import router as clients_router
from app.modules.deliveries.router import router as deliveries_router
from app.modules.delivery_history.router import router as delivery_history_router
from app.modules.packages.router import router as packages_router
from app.modules.recipients.router import router as recipients_router
from app.modules.zones.router import router as zones_router
from app.modules.users.router import router as authentication_router
from app.modules.chatbot.router import router as chatbot_router


# 1. Create FastAPI application
app = FastAPI(
    title="SmartLogi Delivery Management System",
    version="1.0.0",
)


# 2. Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=False,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
    ],
)


# 3. Configure rate limiting
app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)


# 4. Register global exception handlers
register_exception_handlers(app)


# 5. Health check
@app.get("/health")
def health_check():
    return {"status": "ok"}


# 6. Register application routers
app.include_router(authentication_router)
app.include_router(recipients_router)
app.include_router(clients_router)
app.include_router(zones_router)
app.include_router(deliveries_router)
app.include_router(packages_router)
app.include_router(delivery_history_router)
app.include_router(chatbot_router)
