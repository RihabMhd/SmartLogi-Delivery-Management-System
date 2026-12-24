from fastapi import FastAPI, Depends
from app.core.logging import setup_logging
from app.core.exception_handlers import register_exception_handlers
import app.models  
from app.modules.zones.router import router as zones_router
from app.modules.clients.router import router as clients_router
from app.modules.destinataires.router import router as destinataires_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.colis.router import router as colis_router
from app.modules.colis.router_suivi import router as suivi_router
from app.modules.auth.router import router as auth_router
from app.modules.utilisateurs.router import router as utilisateurs_router
from app.modules.auth.dependencies import get_gestionnaire, get_livreur_proprietaire, get_client_proprietaire
from app.modules.colis.router_client import router as colis_client_router
from app.modules.colis.router_livreur import router as colis_livreur_router
from app.modules.chatbot.router import router as chatbot_router

setup_logging()

app = FastAPI(title="SmartLogi DMS")
register_exception_handlers(app)


app.include_router(auth_router)
app.include_router(utilisateurs_router)
app.include_router(zones_router)
app.include_router(clients_router, dependencies=[Depends(get_gestionnaire)])
app.include_router(destinataires_router)
app.include_router(livreurs_router, dependencies=[Depends(get_gestionnaire)])
app.include_router(colis_router, dependencies=[Depends(get_gestionnaire)])
app.include_router(colis_client_router, dependencies=[Depends(get_client_proprietaire)])
app.include_router(colis_livreur_router, dependencies=[Depends(get_livreur_proprietaire)])
app.include_router(suivi_router)
app.include_router(chatbot_router)



@app.get("/")
def root():
    return {"message": "SmartLogi API is running"}