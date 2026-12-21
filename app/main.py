from fastapi import FastAPI
from app.modules.clients.router import router as clients_router
from app.core.exception_handlers import register_exception_handlers
from app.modules.destinataires.router import router as destinataires_router
from app.modules.colis.router import router as colis_router
from app.modules.historique.router import router as historique_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.zones.router import router as zones_router
app = FastAPI(
    title="SmartLogi Delivery Management System",
    version="1.0.0"
)

@app.get("/health")
def health_check():
    return {"status": "ok"} 

register_exception_handlers(app)

app.include_router(destinataires_router)
app.include_router(clients_router)
app.include_router(zones_router)
app.include_router(livreurs_router)
app.include_router(colis_router)
app.include_router(historique_router)
