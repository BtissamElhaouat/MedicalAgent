"""
Client MCP — Connexion au serveur de guidelines médicales.

Se connecte au serveur MCP (mcp_server/server.py) via subprocess stdio
en utilisant langchain-mcp-adapters pour intégrer les outils MCP
comme des outils LangChain natifs.

Le client MCP est utilisé par le ReportAgent pour enrichir le rapport final.

⚠️ ACADÉMIQUE UNIQUEMENT
"""

import os
import sys
import logging
from pathlib import Path
from typing import Optional, List
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# ── Chemin vers le serveur MCP ────────────────────────────────────────────────
MCP_SERVER_PATH = str(
    Path(__file__).parent.parent.parent.parent / "mcp_server" / "server.py"
)


async def get_mcp_tools() -> List:
    """
    Récupère les outils MCP sous forme de LangChain tools.

    Utilise langchain-mcp-adapters pour se connecter au serveur MCP
    via subprocess stdio.

    Returns:
        Liste de LangChain BaseTool instances
    """
    try:
        from langchain_mcp_adapters.client import MultiServerMCPClient

        client = MultiServerMCPClient({
            "medical_guidelines": {
                "command": sys.executable,  # Python courant
                "args": [MCP_SERVER_PATH],
                "transport": "stdio",
            }
        })

        tools = await client.get_tools()
        logger.info(f"MCP: {len(tools)} outils chargés depuis le serveur médical")
        return tools

    except ImportError:
        logger.warning(
            "langchain-mcp-adapters non disponible. "
            "Utilisation des fallbacks intégrés."
        )
        return []
    except Exception as e:
        logger.error(f"Erreur de connexion MCP: {e}")
        return []


async def call_mcp_tool(tool_name: str, **kwargs) -> str:
    """
    Appelle directement un outil MCP par son nom.

    Fallback: si le serveur MCP n'est pas disponible, utilise
    les implémentations Python directes du serveur.

    Args:
        tool_name: Nom de l'outil MCP ("get_medical_guidelines", etc.)
        **kwargs: Arguments de l'outil

    Returns:
        Résultat de l'outil en string
    """
    try:
        tools = await get_mcp_tools()
        tool_map = {t.name: t for t in tools}

        if tool_name in tool_map:
            result = await tool_map[tool_name].ainvoke(kwargs)
            return str(result)

        raise ValueError(f"Outil MCP '{tool_name}' non trouvé")

    except Exception as e:
        logger.warning(f"MCP fallback pour '{tool_name}': {e}")
        return _fallback_mcp_call(tool_name, **kwargs)


def _fallback_mcp_call(tool_name: str, **kwargs) -> str:
    """
    Fallback local si le serveur MCP n'est pas accessible.
    Importe directement les fonctions du serveur MCP.
    """
    try:
        # Import direct des fonctions du serveur MCP (fallback)
        import importlib.util
        spec = importlib.util.spec_from_file_location("mcp_server", MCP_SERVER_PATH)
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            if hasattr(module, tool_name):
                func = getattr(module, tool_name)
                return func(**kwargs)

    except Exception as e:
        logger.error(f"Fallback MCP échoué: {e}")

    return f"[Guidelines MCP indisponibles pour: {kwargs}]"


async def get_guidelines_for_report(
    symptoms: str,
    chief_complaint: str,
    patient_age: Optional[int] = None,
) -> dict:
    """
    Récupère toutes les informations MCP nécessaires pour enrichir le rapport final.

    Args:
        symptoms: Description des symptômes
        chief_complaint: Motif principal de consultation
        patient_age: Âge du patient

    Returns:
        Dict avec guidelines, monitoring_advice, triage_level
    """
    results = {
        "guidelines": "",
        "monitoring_advice": "",
        "triage_level": "",
    }

    try:
        # Guidelines pour le symptôme principal
        results["guidelines"] = await call_mcp_tool(
            "get_medical_guidelines",
            symptom=chief_complaint,
        )

        # Conseils de surveillance
        results["monitoring_advice"] = await call_mcp_tool(
            "get_monitoring_advice",
            condition=chief_complaint,
            severity="modéré",
        )

        # Niveau de triage
        triage_kwargs = {"symptoms_description": symptoms}
        if patient_age is not None:
            triage_kwargs["patient_age"] = patient_age

        results["triage_level"] = await call_mcp_tool(
            "get_triage_level",
            **triage_kwargs,
        )

        logger.info("MCP: Enrichissement du rapport réussi")

    except Exception as e:
        logger.error(f"MCP enrichissement échoué: {e}")

    return results
