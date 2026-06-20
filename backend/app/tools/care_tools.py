"""
Outil recommend_interim_care — Synthèse clinique préliminaire et recommandation intermédiaire.

Génère via LLM :
  - Une synthèse clinique préliminaire (≠ diagnostic médical)
  - Une recommandation intermédiaire prudente

⚠️ ACADÉMIQUE UNIQUEMENT — Ne remplace pas une consultation médicale.
"""

import os
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

# ── LLM ──────────────────────────────────────────────────────────────────────
llm = ChatOllama(model="llama3.2", temperature=0.2, num_predict=150)

ACADEMIC_DISCLAIMER = ""

SYSTEM_PROMPT = """Tu es un assistant virtuel d'aide à l'orientation clinique.

RÈGLES ABSOLUES :
1. Tu génères une "synthèse clinique", PAS un diagnostic médical définitif
2. Tu génères une "recommandation", PAS une prescription
3. Recommande une consultation médicale professionnelle
4. Utilise un langage médical adapté (prudent, nuancé)
5. Rédige en français professionnel, de manière extrêmement concise et courte
6. N'inclus PAS de posologie, de médicaments spécifiques, ni de diagnostic définitif"""


def recommend_interim_care(
    patient_info: dict,
    patient_responses: list,
    mcp_guidelines: str = "",
) -> tuple[str, str]:
    """
    Génère la synthèse clinique et la recommandation.

    Args:
        patient_info: Informations du patient
        patient_responses: Liste des 5 Q&A [{question, answer}]
        mcp_guidelines: Guidelines MCP optionnelles enrichissant l'analyse

    Returns:
        Tuple (diagnostic_summary, interim_care)
    """
    patient_name = patient_info.get("name", "Patient")
    patient_age = patient_info.get("age", "âge inconnu")
    patient_gender = patient_info.get("gender", "non précisé")
    chief_complaint = patient_info.get("chief_complaint", "symptôme non précisé")

    # Formatage de l'anamnèse
    qa_text = "\n".join([
        f"Question {i+1}: {r['question']}\nRéponse {i+1}: {r['answer']}"
        for i, r in enumerate(patient_responses)
    ])

    mcp_section = f"\nGuidelines de référence (MCP) :\n{mcp_guidelines}" if mcp_guidelines else ""

    # ── Génération de la synthèse clinique ────────────────────────────────
    summary_prompt = f"""Patient : {patient_name}, {patient_age} ans, {patient_gender}
Motif de consultation : {chief_complaint}

Anamnèse complète (5 questions) :
{qa_text}
{mcp_section}

Génère une SYNTHÈSE CLINIQUE très concise avec ces sections :

## 1. Tableau clinique présenté
(Résumé objectif en 1-2 phrases)

## 2. Points cliniques saillants
(Maximum 2 points clés sous forme de liste)

## 3. Orientations
(Hypothèses d'orientation clinique au conditionnel)

## 4. Niveau d'urgence perçu
(Faible / Modéré / Élevé avec courte justification)

Commence par : "SYNTHÈSE CLINIQUE — {patient_name}, {patient_age} ans"
Rédige de manière très courte et synthétique.
"""

    summary_response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=summary_prompt),
    ])
    diagnostic_summary = summary_response.content.strip() + ACADEMIC_DISCLAIMER

    # ── Génération de la recommandation ───────────────────────────────────
    care_prompt = f"""Patient : {patient_name}, {patient_age} ans
Motif : {chief_complaint}

Anamnèse :
{qa_text}

Synthèse clinique établie :
{summary_response.content}

Génère une RECOMMANDATION PRUDENTE très concise avec ces sections :

## 1. Orientation clinique recommandée
(Délai et orientation en 1 phrase)

## 2. Conseils de surveillance immédiate
(Maximum 2 points clés)

## 3. Signes d'alarme
(Maximum 2 points critiques nécessitant les urgences)

## 4. Conseils de confort général
(Mesures non médicamenteuses simples)

## 5. À communiquer au médecin
(1 phrase clé)

Commence par : "RECOMMANDATION — Orientation clinique"
Rédige de manière très courte et synthétique. Ne prescris aucun médicament. Recommande la consultation médicale.
"""

    care_response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=care_prompt),
    ])
    interim_care = care_response.content.strip() + ACADEMIC_DISCLAIMER

    return diagnostic_summary, interim_care
