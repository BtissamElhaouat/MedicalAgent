"""
Diagnostic Agent — Collecte des symptômes patient via 5 questions.

Responsabilités :
  1. Générer une question médicale contextuelle via LLM
  2. Interrompre le workflow (interrupt) pour attendre la réponse patient
  3. Stocker la réponse et incrémenter le compteur
  4. Après 5 questions : générer synthèse clinique préliminaire + recommandation

Mécanisme d'interruption :
  - Appelle ask_patient() qui déclenche interrupt() LangGraph
  - Le workflow se suspend et expose la question via l'API
  - La reprise se fait via POST /consultation/resume

⚠️ ACADÉMIQUE UNIQUEMENT — Ne produit pas de diagnostic médical définitif.
"""

import logging
from langchain_core.messages import AIMessage
from app.state import MedicalState
from app.tools.patient_tools import ask_patient, generate_medical_question
from app.tools.care_tools import recommend_interim_care

logger = logging.getLogger(__name__)

# Nombre total de questions à poser
TOTAL_QUESTIONS = 5


def diagnostic_agent_node(state: MedicalState) -> dict:
    """
    Nœud DiagnosticAgent — Pose 5 questions au patient et génère la synthèse.

    Cycle pour chaque question (1 invocation du nœud = 1 question) :
      1. Lire question_count depuis l'état
      2. Générer une question médicale contextuelle (LLM)
      3. Appeler ask_patient() → interrupt() → workflow suspendu
      4. Recevoir la réponse patient lors de la reprise
      5. Stocker Q&A, incrémenter compteur, définir prochain routing

    Après TOTAL_QUESTIONS réponses :
      → Générer synthèse clinique préliminaire + recommandation intermédiaire
      → Router vers physician_review

    Args:
        state: État complet du workflow médical

    Returns:
        Dict de mise à jour de l'état
    """
    question_count = state.get("question_count", 0)
    patient_responses = state.get("patient_responses", [])
    patient_info = state.get("patient_info", {})

    patient_name = patient_info.get("name", "Patient")

    # ── Phase de collecte : poser une question ────────────────────────────
    if question_count < TOTAL_QUESTIONS:
        logger.info(
            f"DIAGNOSTIC_AGENT: Génération question {question_count + 1}/{TOTAL_QUESTIONS} "
            f"pour {patient_name}"
        )

        # Générer la question contextuelle via LLM
        question = generate_medical_question(
            patient_info=patient_info,
            previous_responses=patient_responses,
            question_index=question_count,
        )

        logger.info(f"DIAGNOSTIC_AGENT: Question générée: '{question[:80]}...'")

        # ── INTERRUPTION WORKFLOW — Attente réponse patient ───────────────
        # Le workflow se suspend ici. La reprise se fait via /consultation/resume
        answer = ask_patient(
            question=question,
            question_number=question_count + 1,
            total=TOTAL_QUESTIONS,
        )

        # ── REPRISE — Traitement de la réponse ────────────────────────────
        logger.info(
            f"DIAGNOSTIC_AGENT: Réponse reçue pour Q{question_count + 1}: "
            f"'{str(answer)[:60]}...'"
        )

        # Mise à jour des réponses
        new_responses = patient_responses + [
            {"question": question, "answer": str(answer)}
        ]
        new_count = question_count + 1

        # Message dans la conversation
        msg = AIMessage(
            content=(
                f"[Question {new_count}/{TOTAL_QUESTIONS}] {question}\n"
                f"→ Réponse patient: {str(answer)[:200]}"
            ),
            name="diagnostic_agent",
        )

        if new_count < TOTAL_QUESTIONS:
            # Encore des questions à poser → router en boucle vers diagnostic_agent
            return {
                "question_count": new_count,
                "patient_responses": new_responses,
                "next": "diagnostic_agent",
                "status": "questioning",
                "messages": [msg],
            }

        else:
            # Toutes les questions posées → générer la synthèse clinique
            logger.info(
                f"DIAGNOSTIC_AGENT: 5 questions complètes pour {patient_name}. "
                "Génération de la synthèse clinique préliminaire..."
            )

            # ── Génération synthèse clinique préliminaire ─────────────────
            diagnostic_summary, interim_care = recommend_interim_care(
                patient_info=patient_info,
                patient_responses=new_responses,
            )

            logger.info("DIAGNOSTIC_AGENT: Synthèse générée. Routing → physician_review")

            summary_msg = AIMessage(
                content=(
                    f"[Synthèse Clinique Préliminaire générée pour {patient_name}]\n"
                    f"Questions complétées: {new_count}/{TOTAL_QUESTIONS}\n"
                    "Routing vers Physician Review (Human-in-the-Loop)."
                ),
                name="diagnostic_agent",
            )

            return {
                "question_count": new_count,
                "patient_responses": new_responses,
                "diagnostic_summary": diagnostic_summary,
                "interim_care": interim_care,
                "next": "physician_review",
                "status": "pending_physician",
                "messages": [msg, summary_msg],
            }

    else:
        # question_count >= 5 mais pas encore de synthèse (cas rare)
        # Générer la synthèse si elle manque
        if not state.get("diagnostic_summary"):
            logger.warning("DIAGNOSTIC_AGENT: Génération synthèse en retard (count=5, pas de summary)")
            diagnostic_summary, interim_care = recommend_interim_care(
                patient_info=patient_info,
                patient_responses=patient_responses,
            )
            return {
                "diagnostic_summary": diagnostic_summary,
                "interim_care": interim_care,
                "next": "physician_review",
                "status": "pending_physician",
            }

        # Synthèse déjà disponible → router vers physician_review
        return {
            "next": "physician_review",
            "status": "pending_physician",
        }
