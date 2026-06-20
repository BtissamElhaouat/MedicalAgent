"""
API FastAPI — Interface REST du système multi-agents médical.

Endpoints disponibles :
  POST /sessions/start              → Créer une nouvelle session
  POST /consultation/start          → Démarrer une consultation
  POST /consultation/resume         → Reprendre après interruption (patient/médecin)
  GET  /consultation/{thread_id}    → État courant de la consultation
  GET  /consultation/{thread_id}/report → Rapport final

⚠️ ACADÉMIQUE UNIQUEMENT — Ce système ne remplace pas une consultation médicale.
"""

import uuid
import logging
import os
from contextlib import asynccontextmanager
from typing import Optional, Any, Dict

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from langgraph.types import Command
from dotenv import load_dotenv

from app.graph import init_graph, close_graph, get_graph

load_dotenv()

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=getattr(logging, os.environ.get("LOG_LEVEL", "INFO")),
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ── Lifespan — Init/Cleanup ──────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialise le graph LangGraph au démarrage de l'API."""
    logger.info("🚀 Démarrage de l'API Médicale Multi-Agents...")
    await init_graph()
    logger.info("✅ Graph LangGraph initialisé avec SQLite")
    yield
    logger.info("🛑 Arrêt de l'API...")
    await close_graph()
    logger.info("✅ Connexions fermées")


# ── Application FastAPI ───────────────────────────────────────────────────────
app = FastAPI(
    title="Plateforme de Consultation Clinique — API",
    description=(
        "API REST pour le workflow d'orientation clinique. "
        "Ce système ne remplace pas une consultation médicale."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS pour Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://localhost:3000",
        "*",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Modèles Pydantic ─────────────────────────────────────────────────────────

class PatientInfo(BaseModel):
    """Informations du patient pour démarrer une consultation."""
    name: str = Field(..., description="Nom complet du patient", example="Jean Dupont")
    age: int = Field(..., description="Âge en années", ge=0, le=150, example=45)
    gender: str = Field(..., description="Genre du patient", example="M")
    chief_complaint: str = Field(..., description="Motif de consultation principal", example="douleur thoracique")


class SessionStartResponse(BaseModel):
    """Réponse à la création de session."""
    thread_id: str
    message: str
    status: str


class ConsultationStartRequest(BaseModel):
    """Requête pour démarrer une consultation."""
    thread_id: Optional[str] = Field(None, description="ID de session (auto-généré si absent)")
    patient_info: PatientInfo


class ResumeRequest(BaseModel):
    """Requête pour reprendre le workflow après interruption."""
    thread_id: str = Field(..., description="ID de la session à reprendre")
    resume_value: Any = Field(..., description="Valeur de reprise (réponse patient ou médecin)")


class ConsultationResponse(BaseModel):
    """Réponse générique d'une opération de consultation."""
    thread_id: str
    status: str
    current_interrupt: Optional[Dict] = None
    state: Optional[Dict] = None
    message: Optional[str] = None


# ── Helpers ──────────────────────────────────────────────────────────────────

def serialize_state(state_values: dict) -> dict:
    """Sérialise l'état LangGraph pour la réponse JSON."""
    result = {}
    for key, value in state_values.items():
        if key == "messages":
            # Sérialiser les messages LangChain
            result[key] = [
                {
                    "type": msg.__class__.__name__,
                    "content": msg.content[:500] if hasattr(msg, "content") else str(msg),
                    "name": getattr(msg, "name", None),
                }
                for msg in (value or [])
            ]
        else:
            result[key] = value
    return result


async def run_until_interrupt(
    graph,
    input_data: Any,
    config: dict,
) -> tuple[Optional[dict], dict]:
    """
    Exécute le graph jusqu'à la prochaine interruption ou la fin.

    Args:
        graph: CompiledStateGraph
        input_data: Input initial ou Command(resume=...)
        config: Config LangGraph avec thread_id

    Returns:
        Tuple (interrupt_value, current_state_values)
    """
    current_interrupt = None

    async for event in graph.astream(
        input_data,
        config,
        stream_mode="updates",
    ):
        logger.debug(f"Event: {list(event.keys())}")

        if "__interrupt__" in event:
            interrupts = event["__interrupt__"]
            if interrupts:
                current_interrupt = interrupts[0].value
                logger.info(f"Interruption détectée: type={current_interrupt.get('type', 'unknown')}")
            break

    # Récupérer l'état courant
    state_snapshot = await graph.aget_state(config)
    state_values = state_snapshot.values if state_snapshot else {}

    return current_interrupt, state_values


def determine_status(interrupt_value: Optional[dict], state_values: dict) -> str:
    """Détermine le statut de la consultation depuis l'état et l'interruption."""
    if interrupt_value:
        interrupt_type = interrupt_value.get("type", "")
        if interrupt_type == "patient_question":
            return "awaiting_patient"
        elif interrupt_type == "physician_review":
            return "awaiting_physician"

    # Vérifier l'état directement
    return state_values.get("status", "running")


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/", tags=["Info"])
async def root():
    """Point d'entrée de l'API."""
    return {
        "service": "Plateforme de Consultation Clinique",
        "version": "1.0.0",
        "status": "operational",
        "disclaimer": "Ce système ne remplace pas une consultation médicale.",
        "docs": "/docs",
    }


@app.get("/health", tags=["Info"])
async def health_check():
    """Vérification de l'état de santé de l'API."""
    graph = get_graph()
    return {
        "status": "healthy" if graph is not None else "degraded",
        "graph_initialized": graph is not None,
        "message": "API opérationnelle" if graph else "Graph non initialisé",
    }


@app.post(
    "/sessions/start",
    response_model=SessionStartResponse,
    tags=["Sessions"],
    summary="Créer une nouvelle session de consultation",
)
async def create_session():
    """
    Crée une nouvelle session de consultation médicale.

    Retourne un thread_id unique à utiliser pour toutes
    les opérations ultérieures de cette consultation.
    """
    thread_id = str(uuid.uuid4())
    logger.info(f"Nouvelle session créée: {thread_id}")

    return SessionStartResponse(
        thread_id=thread_id,
        message="Session créée. Utilisez POST /consultation/start pour démarrer.",
        status="created",
    )


@app.post(
    "/consultation/start",
    response_model=ConsultationResponse,
    tags=["Consultation"],
    summary="Démarrer une consultation",
)
async def start_consultation(request: ConsultationStartRequest):
    """
    Démarre le workflow de consultation médicale.

    Lance le graph LangGraph avec les informations patient.
    Le workflow s'exécute jusqu'à la première interruption
    (première question patient).

    Returns:
        État courant + première question à poser au patient
    """
    graph = get_graph()
    if not graph:
        raise HTTPException(status_code=503, detail="Graph non initialisé")

    # Générer thread_id si non fourni
    thread_id = request.thread_id or str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}

    logger.info(
        f"Démarrage consultation: thread={thread_id}, "
        f"patient={request.patient_info.name}, "
        f"motif={request.patient_info.chief_complaint}"
    )

    # ── État initial du workflow ───────────────────────────────────────────
    initial_state = {
        "messages": [],
        "next": "diagnostic_agent",
        "patient_info": request.patient_info.model_dump(),
        "question_count": 0,
        "patient_responses": [],
        "diagnostic_summary": "",
        "interim_care": "",
        "physician_treatment": "",
        "physician_notes": "",
        "final_report": "",
        "thread_id": thread_id,
        "status": "initializing",
    }

    try:
        # ── Lancer le workflow jusqu'à la première interruption ───────────
        current_interrupt, state_values = await run_until_interrupt(
            graph, initial_state, config
        )

        status = determine_status(current_interrupt, state_values)

        logger.info(
            f"Consultation démarrée: thread={thread_id}, "
            f"status={status}, interrupt={current_interrupt is not None}"
        )

        return ConsultationResponse(
            thread_id=thread_id,
            status=status,
            current_interrupt=current_interrupt,
            state=serialize_state(state_values),
            message=(
                f"Consultation démarrée. "
                f"Question {state_values.get('question_count', 0) + 1}/5 en attente."
                if current_interrupt
                else "Consultation complète"
            ),
        )

    except Exception as e:
        logger.error(f"Erreur démarrage consultation {thread_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors du démarrage de la consultation: {str(e)}"
        )


@app.post(
    "/consultation/resume",
    response_model=ConsultationResponse,
    tags=["Consultation"],
    summary="Reprendre le workflow après interruption",
)
async def resume_consultation(request: ResumeRequest):
    """
    Reprend le workflow médical après une interruption.

    Utilisé pour :
    1. Fournir la réponse patient à une question (resume_value = "réponse texte")
    2. Fournir la saisie médecin (resume_value = {"treatment": "...", "notes": "..."})

    Le workflow reprend depuis l'interruption et s'exécute jusqu'à la
    prochaine interruption ou la fin.
    """
    graph = get_graph()
    if not graph:
        raise HTTPException(status_code=503, detail="Graph non initialisé")

    thread_id = request.thread_id
    config = {"configurable": {"thread_id": thread_id}}

    logger.info(f"Reprise consultation: thread={thread_id}")

    try:
        # ── Reprendre le workflow avec la valeur fournie ──────────────────
        resume_command = Command(resume=request.resume_value)

        current_interrupt, state_values = await run_until_interrupt(
            graph, resume_command, config
        )

        status = determine_status(current_interrupt, state_values)

        logger.info(
            f"Workflow repris: thread={thread_id}, "
            f"status={status}, q_count={state_values.get('question_count', 0)}"
        )

        # Message d'aide selon le statut
        if status == "awaiting_patient":
            q_num = state_values.get("question_count", 0)
            msg = f"Question {q_num + 1}/5 en attente de réponse patient."
        elif status == "awaiting_physician":
            msg = "Synthèse clinique disponible. En attente de la revue médicale."
        elif status == "complete":
            msg = "Consultation terminée. Rapport final disponible."
        else:
            msg = f"Workflow en cours (status: {status})"

        return ConsultationResponse(
            thread_id=thread_id,
            status=status,
            current_interrupt=current_interrupt,
            state=serialize_state(state_values),
            message=msg,
        )

    except Exception as e:
        logger.error(f"Erreur reprise consultation {thread_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la reprise: {str(e)}"
        )


@app.get(
    "/consultation/{thread_id}",
    response_model=ConsultationResponse,
    tags=["Consultation"],
    summary="Obtenir l'état courant d'une consultation",
)
async def get_consultation_state(thread_id: str):
    """
    Retourne l'état complet courant d'une consultation.

    Permet de polling l'état sans modifier le workflow.
    """
    graph = get_graph()
    if not graph:
        raise HTTPException(status_code=503, detail="Graph non initialisé")

    config = {"configurable": {"thread_id": thread_id}}

    try:
        state_snapshot = await graph.aget_state(config)

        if not state_snapshot or not state_snapshot.values:
            raise HTTPException(
                status_code=404,
                detail=f"Consultation '{thread_id}' non trouvée"
            )

        state_values = state_snapshot.values

        # Vérifier s'il y a une interruption active
        current_interrupt = None
        if hasattr(state_snapshot, "tasks") and state_snapshot.tasks:
            for task in state_snapshot.tasks:
                if hasattr(task, "interrupts") and task.interrupts:
                    current_interrupt = task.interrupts[0].value
                    break

        status = determine_status(current_interrupt, state_values)

        return ConsultationResponse(
            thread_id=thread_id,
            status=status,
            current_interrupt=current_interrupt,
            state=serialize_state(state_values),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur récupération état {thread_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la récupération de l'état: {str(e)}"
        )


@app.get(
    "/consultation/{thread_id}/report",
    tags=["Rapport"],
    summary="Obtenir le rapport final de consultation",
)
async def get_final_report(thread_id: str):
    """
    Retourne le rapport final de consultation.

    Disponible uniquement si le workflow est terminé (status='complete').
    """
    graph = get_graph()
    if not graph:
        raise HTTPException(status_code=503, detail="Graph non initialisé")

    config = {"configurable": {"thread_id": thread_id}}

    try:
        state_snapshot = await graph.aget_state(config)

        if not state_snapshot or not state_snapshot.values:
            raise HTTPException(
                status_code=404,
                detail=f"Consultation '{thread_id}' non trouvée"
            )

        state_values = state_snapshot.values
        final_report = state_values.get("final_report", "")

        if not final_report:
            return JSONResponse(
                status_code=202,
                content={
                    "thread_id": thread_id,
                    "status": state_values.get("status", "unknown"),
                    "message": "Rapport non encore disponible. La consultation est toujours en cours.",
                    "report": None,
                }
            )

        return {
            "thread_id": thread_id,
            "status": "complete",
            "patient_name": state_values.get("patient_info", {}).get("name", "Patient"),
            "report": final_report,
            "summary": {
                "question_count": state_values.get("question_count", 0),
                "has_physician_review": bool(state_values.get("physician_treatment")),
                "chief_complaint": state_values.get("patient_info", {}).get("chief_complaint", ""),
            },
            "disclaimer": "Ce système ne remplace pas une consultation médicale.",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur rapport {thread_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la récupération du rapport: {str(e)}"
        )
