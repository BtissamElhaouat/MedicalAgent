"""
Report Agent — Génération du rapport final structuré.

Compile toutes les données du workflow pour produire un rapport
clinique complet incluant :
  - Données patient
  - Anamnèse complète (5 Q&A)
  - Synthèse clinique préliminaire
  - Recommandation intermédiaire
  - Traitement/conduite à tenir du médecin
  - Enrichissement MCP (guidelines, triage, surveillance)
"""

import asyncio
import logging
from datetime import datetime
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from app.state import MedicalState
import os
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ── LLM pour la génération du rapport ────────────────────────────────────────
llm = ChatOllama(
    model="llama3.2",
    temperature=0.1,  # Très déterministe pour le rapport
)

# ── Modèle de rapport ─────────────────────────────────────────────────────────
REPORT_TEMPLATE = """
# 🩺 RAPPORT DE CONSULTATION MÉDICALE

**📅 Date de consultation :** {date}
**🔑 Référence session :** `{thread_id}`

---

## 1. INFORMATIONS PATIENT
{patient_section}

## 2. ANAMNÈSE COMPLÈTE (5 QUESTIONS)
{anamnese_section}

## 3. SYNTHÈSE CLINIQUE PRÉLIMINAIRE
{diagnostic_summary}

## 4. RECOMMANDATION INTERMÉDIAIRE
{interim_care}

## 5. REVUE MÉDICALE — TRAITEMENT ET CONDUITE À TENIR
{physician_section}

## 6. DONNÉES DE RÉFÉRENCE (MCP)
{mcp_section}

## 7. SYNTHÈSE FINALE ET ORIENTATION
{final_synthesis}

---
*Généré par : Système Multi-Agents Médical v1.0*
*Technologie : LangGraph + LangChain + MCP*
"""


def report_agent_node(state: MedicalState) -> dict:
    """
    Nœud ReportAgent — Génère le rapport final de consultation.

    Compile toutes les données du workflow et génère un rapport
    structuré avec mention légale obligatoire.

    Args:
        state: État complet du workflow médical

    Returns:
        Dict avec final_report et status="complete"
    """
    patient_info = state.get("patient_info", {})
    patient_responses = state.get("patient_responses", [])
    diagnostic_summary = state.get("diagnostic_summary", "")
    interim_care = state.get("interim_care", "")
    physician_treatment = state.get("physician_treatment", "")
    physician_notes = state.get("physician_notes", "")
    thread_id = state.get("thread_id", "N/A")

    patient_name = patient_info.get("name", "Patient")
    logger.info(f"REPORT_AGENT: Génération du rapport final pour {patient_name}")

    # ── Section patient ───────────────────────────────────────────────────
    patient_section = (
        f"  Nom          : {patient_info.get('name', 'Non renseigné')}\n"
        f"  Âge          : {patient_info.get('age', 'Non renseigné')} ans\n"
        f"  Genre        : {patient_info.get('gender', 'Non renseigné')}\n"
        f"  Motif        : {patient_info.get('chief_complaint', 'Non renseigné')}"
    )

    # ── Section anamnèse ─────────────────────────────────────────────────
    anamnese_lines = []
    for i, resp in enumerate(patient_responses):
        anamnese_lines.append(f"  Question {i+1} : {resp['question']}")
        anamnese_lines.append(f"  Réponse  {i+1} : {resp['answer']}")
        if i < len(patient_responses) - 1:
            anamnese_lines.append("")
    anamnese_section = "\n".join(anamnese_lines) if anamnese_lines else "  Aucune anamnèse enregistrée"

    # ── Section médecin ─────────────────────────────────────────────────
    physician_section = (
        f"  Traitement / Conduite à tenir :\n"
        f"  {physician_treatment}\n\n"
        f"  Notes cliniques complémentaires :\n"
        f"  {physician_notes if physician_notes else 'Aucune note complémentaire'}"
    )

    # ── Données MCP ──────────────────────────────────────────────────────
    try:
        mcp_data = asyncio.get_event_loop().run_until_complete(
            _get_mcp_enrichment(patient_info, patient_responses)
        )
    except Exception as e:
        logger.warning(f"REPORT_AGENT: MCP enrichissement ignoré: {e}")
        mcp_data = {"guidelines": "Indisponible", "monitoring_advice": "Indisponible", "triage_level": "Indisponible"}

    mcp_section = (
        f"  Guidelines cliniques (MCP) :\n"
        f"  {mcp_data.get('guidelines', 'Indisponible')[:800]}\n\n"
        f"  Évaluation triage préliminaire (MCP) :\n"
        f"  {mcp_data.get('triage_level', 'Indisponible')[:400]}"
    )

    # ── Synthèse finale via LLM ──────────────────────────────────────────
    final_synthesis = _generate_final_synthesis(
        patient_info=patient_info,
        diagnostic_summary=diagnostic_summary,
        interim_care=interim_care,
        physician_treatment=physician_treatment,
    )

    # ── Assemblage du rapport ────────────────────────────────────────────
    final_report = REPORT_TEMPLATE.format(
        date=datetime.now().strftime("%d/%m/%Y à %H:%M"),
        thread_id=thread_id,
        patient_section=patient_section,
        anamnese_section=anamnese_section,
        diagnostic_summary=diagnostic_summary,
        interim_care=interim_care,
        physician_section=physician_section,
        mcp_section=mcp_section,
        final_synthesis=final_synthesis,
    )

    logger.info(f"REPORT_AGENT: Rapport généré ({len(final_report)} caractères). Workflow terminé.")

    msg = AIMessage(
        content=f"[Rapport Final généré pour {patient_name}] — {len(final_report)} caractères",
        name="report_agent",
    )

    return {
        "final_report": final_report,
        "next": "__end__",
        "status": "complete",
        "messages": [msg],
    }


def _generate_final_synthesis(
    patient_info: dict,
    diagnostic_summary: str,
    interim_care: str,
    physician_treatment: str,
) -> str:
    """Génère une synthèse finale concise via LLM."""
    try:
        prompt = f"""Patient: {patient_info.get('name')}, {patient_info.get('age')} ans
Motif: {patient_info.get('chief_complaint')}

En 3-4 phrases synthétiques, rédige une CONCLUSION D'ORIENTATION CLINIQUE qui récapitule:
1. Le tableau clinique présenté (1 phrase)
2. L'orientation recommandée (1 phrase)
3. Les points de vigilance essentiels (1-2 phrases)

Utilise le conditionnel et les termes cliniques appropriés."""

        response = llm.invoke([
            SystemMessage(content="Tu génères des conclusions d'orientation clinique. Sois concis et prudent."),
            HumanMessage(content=prompt),
        ])
        return f"  {response.content.strip()}"
    except Exception as e:
        logger.error(f"Génération synthèse finale échouée: {e}")
        return "  Synthèse finale non disponible. Veuillez consulter un médecin."


async def _get_mcp_enrichment(patient_info: dict, patient_responses: list) -> dict:
    """Récupère les données MCP pour enrichir le rapport."""
    try:
        from app.tools.mcp_client import get_guidelines_for_report

        symptoms_text = " ".join([r["answer"] for r in patient_responses])

        return await get_guidelines_for_report(
            symptoms=symptoms_text,
            chief_complaint=patient_info.get("chief_complaint", ""),
            patient_age=patient_info.get("age"),
        )
    except Exception as e:
        logger.error(f"MCP enrichissement: {e}")
        return {}
