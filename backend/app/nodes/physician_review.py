"""
Physician Review — Revue médicale avec Human-in-the-Loop.

Ce nœud implémente l'interruption obligatoire du workflow pour
la validation par un médecin. Le médecin reçoit la synthèse clinique
préliminaire et doit fournir :
  - Traitement / conduite à tenir
  - Notes cliniques complémentaires

Mécanisme :
  - interrupt() LangGraph suspend le workflow
  - Le médecin accède à l'interface de revue
  - Soumission via POST /consultation/resume avec physician input
  - Le workflow reprend et route vers le ReportAgent

⚠️ ACADÉMIQUE UNIQUEMENT — Ce système ne remplace pas une consultation médicale.
"""

import logging
from langchain_core.messages import AIMessage
from langgraph.types import interrupt
from app.state import MedicalState

logger = logging.getLogger(__name__)


def physician_review_node(state: MedicalState) -> dict:
    """
    Nœud PhysicianReview — Interruption Human-in-the-Loop pour revue médicale.

    Présente au médecin :
      - La synthèse clinique préliminaire (générée par DiagnosticAgent)
      - La recommandation intermédiaire
      - Les informations patient
      - Le détail de l'anamnèse

    Attend du médecin :
      - physician_treatment: Traitement et conduite à tenir proposés
      - physician_notes: Notes cliniques complémentaires

    Args:
        state: État complet du workflow médical

    Returns:
        Dict de mise à jour avec physician_treatment et physician_notes
    """
    patient_info = state.get("patient_info", {})
    diagnostic_summary = state.get("diagnostic_summary", "")
    interim_care = state.get("interim_care", "")
    patient_responses = state.get("patient_responses", [])

    patient_name = patient_info.get("name", "Patient")
    patient_age = patient_info.get("age", "?")

    logger.info(
        f"PHYSICIAN_REVIEW: Interruption workflow pour revue médicale — "
        f"Patient: {patient_name}, {patient_age} ans"
    )

    # ── Compilation du dossier médical pour le médecin ───────────────────
    qa_summary = "\n".join([
        f"  Q{i+1}: {r['question']}\n  R{i+1}: {r['answer']}"
        for i, r in enumerate(patient_responses)
    ])

    physician_dossier = {
        "patient_info": patient_info,
        "anamnese": patient_responses,
        "diagnostic_summary": diagnostic_summary,
        "interim_care": interim_care,
        "qa_formatted": qa_summary,
    }

    # ── INTERRUPTION WORKFLOW — Attente saisie médecin ───────────────────
    # Le workflow se suspend ici.
    # Reprise via POST /consultation/resume avec:
    # {
    #   "thread_id": "...",
    #   "resume_value": {
    #     "treatment": "...",
    #     "notes": "..."
    #   }
    # }
    physician_input = interrupt({
        "type": "physician_review",
        "message": (
            f"Revue médicale requise — Patient: {patient_name}, {patient_age} ans\n"
            "Veuillez consulter la synthèse clinique et compléter le formulaire de revue."
        ),
        "dossier": physician_dossier,
        "required_fields": ["treatment", "notes"],
    })

    # ── REPRISE — Traitement de la saisie médecin ─────────────────────────
    logger.info(
        f"PHYSICIAN_REVIEW: Saisie médecin reçue pour {patient_name}"
    )

    # Extraire les données du médecin
    if isinstance(physician_input, dict):
        physician_treatment = physician_input.get("treatment", "Non renseigné")
        physician_notes = physician_input.get("notes", "Aucune note complémentaire")
    else:
        # Format string simple (compatibilité)
        physician_treatment = str(physician_input)
        physician_notes = ""

    logger.info(
        f"PHYSICIAN_REVIEW: Traitement enregistré. Routing → report_agent"
    )

    # Message de confirmation dans la conversation
    msg = AIMessage(
        content=(
            f"[Revue Médicale Complétée — {patient_name}]\n"
            f"Traitement/conduite à tenir : {physician_treatment[:200]}...\n"
            "Routing vers Report Agent pour génération du rapport final."
        ),
        name="physician_review",
    )

    return {
        "physician_treatment": physician_treatment,
        "physician_notes": physician_notes,
        "next": "report_agent",
        "status": "reporting",
        "messages": [msg],
    }
