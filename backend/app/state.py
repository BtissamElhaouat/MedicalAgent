"""
État central du workflow médical multi-agents.
Utilise TypedDict pour définir le schéma LangGraph.

⚠️ ACADÉMIQUE UNIQUEMENT - Ce système ne fournit aucun diagnostic médical définitif.
"""

from typing import TypedDict, Annotated, List, Dict, Optional
from langgraph.graph.message import add_messages


class MedicalState(TypedDict):
    """
    État complet du workflow de consultation médicale multi-agents.

    Ce système simule un workflow d'orientation clinique préliminaire.
    Il ne remplace pas une consultation médicale professionnelle.
    """

    # ── Messages LangChain (accumulés automatiquement) ──────────────────
    messages: Annotated[list, add_messages]

    # ── Routing superviseur ──────────────────────────────────────────────
    next: str
    # Valeurs: "diagnostic_agent" | "physician_review" | "report_agent" | "__end__"

    # ── Informations patient ─────────────────────────────────────────────
    patient_info: Dict
    # Structure attendue:
    # {
    #   "name": str,
    #   "age": int,
    #   "gender": str,           # "M" / "F" / "Autre"
    #   "chief_complaint": str   # Motif de consultation principal
    # }

    # ── Phase diagnostique (5 questions) ────────────────────────────────
    question_count: int
    # Compteur de questions posées (0 → 5)

    patient_responses: List[Dict]
    # Liste de {"question": str, "answer": str}
    # Accumulée au fil des interruptions

    # ── Sorties cliniques académiques ────────────────────────────────────
    diagnostic_summary: str
    # Synthèse clinique préliminaire (générée après 5 questions)

    interim_care: str
    # Recommandation intermédiaire prudente (orientations, surveillance)

    # ── Revue médecin (Human-in-the-Loop) ───────────────────────────────
    physician_treatment: str
    # Traitement/conduite à tenir proposé par le médecin

    physician_notes: str
    # Notes cliniques complémentaires du médecin

    # ── Rapport final ────────────────────────────────────────────────────
    final_report: str
    # Rapport complet structuré avec mention légale

    # ── Gestion du workflow ──────────────────────────────────────────────
    thread_id: str
    # Identifiant unique de la session de consultation

    status: str
    # "initializing"      → Session créée
    # "questioning"       → Collecte des symptômes en cours
    # "awaiting_patient"  → Attente réponse patient (interrupt actif)
    # "pending_physician" → Attente revue médecin
    # "awaiting_physician"→ Physician review interrupt actif
    # "reporting"         → Génération du rapport
    # "complete"          → Consultation terminée
