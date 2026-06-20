"""
Outil ask_patient — Interruption du workflow pour recueillir les réponses patient.

Utilise le mécanisme interrupt() de LangGraph (Human-in-the-Loop).
Le workflow se suspend, expose la question via l'API FastAPI,
attend la réponse du patient, puis reprend.

⚠️ ACADÉMIQUE UNIQUEMENT
"""

import os
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import interrupt
from langchain_ollama import ChatOllama

# ── LLM ──────────────────────────────────────────────────────────────────────
llm = ChatOllama(model="llama3.2")

# ── Prompts pour la génération de questions ───────────────────────────────────
QUESTION_FOCUS = {
    0: (
        "Demandez de décrire précisément le symptôme principal : "
        "nature exacte, localisation, caractère de la sensation."
    ),
    1: (
        "Demandez la durée du symptôme : "
        "depuis quand, mode de début (brutal ou progressif), évolution dans le temps."
    ),
    2: (
        "Demandez d'évaluer l'intensité sur une échelle de 0 à 10, "
        "et ce qui aggrave ou soulage le symptôme."
    ),
    3: (
        "Demandez s'il existe des symptômes associés importants : "
        "fièvre, nausées, vomissements, vertiges, essoufflement, sueurs, troubles du transit."
    ),
    4: (
        "Demandez les antécédents médicaux pertinents, "
        "les traitements en cours et les allergies connues."
    ),
}


def generate_medical_question(
    patient_info: dict,
    previous_responses: list,
    question_index: int,
) -> str:
    """
    Génère une question médicale contextuelle via LLM.

    Args:
        patient_info: Informations du patient (name, age, gender, chief_complaint)
        previous_responses: Liste des Q&A précédentes [{"question": ..., "answer": ...}]
        question_index: Index 0-4 de la question à générer

    Returns:
        La question médicale générée (str)
    """
    patient_name = patient_info.get("name", "Patient")
    patient_age = patient_info.get("age", "âge inconnu")
    patient_gender = patient_info.get("gender", "non précisé")
    chief_complaint = patient_info.get("chief_complaint", "symptôme non précisé")

    # Contexte des échanges précédents
    context_lines = []
    for i, resp in enumerate(previous_responses):
        context_lines.append(f"Q{i+1}: {resp['question']}")
        context_lines.append(f"R{i+1}: {resp['answer']}")
    context = "\n".join(context_lines) if context_lines else "Aucune question précédente."

    system_prompt = (
        "Tu es un assistant de triage médical professionnel. "
        "Tu mènes une anamnèse structurée de façon professionnelle, bienveillante et claire. "
        "Règles strictes :\n"
        "- Pose UNE SEULE question à la fois\n"
        "- Question courte et directe (1-2 phrases maximum)\n"
        "- Langage accessible, sans jargon excessif\n"
        "- Adapte ta question au contexte clinique déjà recueilli\n"
        "- Rédige en français uniquement\n"
        "- NE fournis pas d'informations médicales ou de conseils, tu poses seulement des questions"
    )

    user_prompt = (
        f"Patient : {patient_name}, {patient_age} ans, {patient_gender}\n"
        f"Motif de consultation : {chief_complaint}\n\n"
        f"Échanges précédents :\n{context}\n\n"
        f"Instruction : {QUESTION_FOCUS.get(question_index, 'Pose une question pertinente.')}\n\n"
        f"Génère la question {question_index + 1}/5 (une seule question, sans introduction) :"
    )

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ])
    return response.content.strip()


def ask_patient(question: str, question_number: int, total: int = 5) -> str:
    """
    Outil principal : interrompt le workflow LangGraph pour poser une question au patient.

    Cette fonction déclenche un interrupt() LangGraph qui suspend l'exécution
    du graph. La reprise se fait via POST /consultation/resume avec la réponse patient.

    Args:
        question: La question médicale à poser
        question_number: Numéro de la question (1–5)
        total: Total de questions dans la session (5)

    Returns:
        La réponse du patient (str), après reprise du workflow.
    """
    # ── Suspension du workflow — attente réponse patient ─────────────────
    answer = interrupt({
        "type": "patient_question",
        "question": question,
        "question_number": question_number,
        "total_questions": total,
        "progress_percent": int((question_number / total) * 100),
    })

    # Retourne la réponse reçue lors de la reprise
    return answer
