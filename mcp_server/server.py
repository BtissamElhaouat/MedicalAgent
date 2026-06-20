"""
Serveur MCP (Model Context Protocol) — Guidelines Médicales Académiques
========================================================================
Fournit des outils de référence clinique générale pour le système multi-agents.
Utilise FastMCP pour exposer les outils via le protocole MCP standard (stdio/SSE).

Outils disponibles :
  - get_medical_guidelines(symptom)         → Guidelines cliniques générales
  - get_monitoring_advice(condition, severity) → Conseils de surveillance
  - get_triage_level(symptoms, age)         → Niveau de triage préliminaire

"""

from fastmcp import FastMCP
from typing import Optional

# ── Initialisation du serveur MCP ─────────────────────────────────────────────
mcp = FastMCP(
    name="MedicalGuidelinesServer",
    instructions=(
        "Serveur MCP académique fournissant des guidelines médicales générales. "
        "Ces informations sont exclusivement à visée académique et ne remplacent "
        "pas un avis médical professionnel."
    ),
)

# ── Base de données des guidelines (académiques) ──────────────────────────────
MEDICAL_GUIDELINES: dict = {
    "douleur thoracique": {
        "description": "Douleur ou gêne dans la région thoracique",
        "conseils": [
            "Évaluer la localisation précise, l'irradiation (épaule, bras gauche, mâchoire) et le caractère (constrictif, brûlure, point)",
            "Rechercher les facteurs de risque cardiovasculaires (tabac, HTA, diabète, antécédents familiaux)",
            "Évaluer les signes associés : dyspnée, sudation, nausées, palpitations",
            "Mesurer les constantes vitales si matériel disponible",
            "Signes d'alarme majeurs : irradiation bras gauche/mâchoire, sudation froide, sensation de mort imminente",
        ],
        "niveau_urgence": "Modéré à ÉLEVÉ — Consultation médicale rapide ou urgences selon présentation",
        "reference": "ACC/AHA Guidelines for Chest Pain 2021 — European Heart Journal",
    },
    "fièvre": {
        "description": "Température corporelle supérieure à 38°C",
        "conseils": [
            "Mesurer la température régulièrement (toutes les 4-6 heures)",
            "Maintenir une hydratation abondante (eau, bouillons)",
            "Surveiller les signes associés : frissons, céphalées, éruption cutanée, raideur de nuque",
            "Raideur de nuque + fièvre + céphalée → urgence absolue (méningite possible)",
            "Purpura pétéchial + fièvre → urgence absolue (purpura fulminans)",
            "Fièvre > 3 jours ou > 39.5°C → consultation médicale",
            "Fièvre chez nourrisson < 3 mois → consultation médicale immédiate",
        ],
        "niveau_urgence": "Variable selon l'intensité, la durée et les signes associés",
        "reference": "WHO Fever Management Guidelines — Société Française de Pédiatrie",
    },
    "cephalee": {
        "description": "Maux de tête / céphalées",
        "conseils": [
            "Évaluer l'intensité (EVA 0-10), le caractère (pulsatile, en casque, étau) et la localisation",
            "Rechercher la photophobie, phonophobie, nausées (signes migraineux)",
            "Céphalée brutale 'en coup de tonnerre' → urgence absolue (hémorragie sous-arachnoïdienne)",
            "Céphalée + fièvre + raideur de nuque → urgence absolue",
            "Céphalée + troubles visuels + HTA connue → consultation urgente",
            "Tenir un agenda des céphalées si récurrentes",
        ],
        "niveau_urgence": "Variable — Dépend de la présentation et des signes associés",
        "reference": "International Headache Society Guidelines 2018",
    },
    "dyspnee": {
        "description": "Difficultés respiratoires / essoufflement",
        "conseils": [
            "Évaluer la saturation en oxygène si oxymètre disponible (SpO2 normale > 95%)",
            "Adopter une position semi-assise pour faciliter la respiration",
            "Identifier les facteurs déclenchants (effort, allergie, infection)",
            "SpO2 < 94% ou dyspnée sévère au repos → consultation urgente",
            "Dyspnée + douleur thoracique + gonflement d'un membre → suspicion embolie pulmonaire (urgence)",
            "Éviter les efforts physiques jusqu'à évaluation médicale",
        ],
        "niveau_urgence": "Modéré à ÉLEVÉ selon intensité et signes associés",
        "reference": "ERS/ATS Dyspnea Guidelines — SPLF Recommandations",
    },
    "douleur abdominale": {
        "description": "Douleurs dans la région abdominale",
        "conseils": [
            "Localiser précisément la douleur (fosse iliaque droite/gauche, épigastre, hypogastre)",
            "Évaluer les signes associés : nausées, vomissements, diarrhée, constipation, fièvre",
            "Rechercher une défense ou contracture abdominale",
            "Douleur fosse iliaque droite + fièvre → suspicion appendicite (consultation urgente)",
            "Douleur épigastrique + irradiation dos → pancréas (consultation urgente)",
            "Douleur brutale intense d'emblée → urgence médicale",
        ],
        "niveau_urgence": "Variable selon localisation, intensité et signes associés",
        "reference": "ACG Clinical Guidelines — Société Nationale Française de Gastro-Entérologie",
    },
    "vertiges": {
        "description": "Sensations vertigineuses, instabilité",
        "conseils": [
            "Différencier vertige vrai (rotation) de sensation d'instabilité ou de malaise",
            "Évaluer les signes associés : nausées, vomissements, acouphènes, baisse d'audition",
            "Vertiges + troubles visuels + troubles de la marche → urgence neurologique",
            "Position allongée pendant les crises",
            "Éviter la conduite de véhicule",
            "Consultation médicale recommandée pour évaluation initiale",
        ],
        "niveau_urgence": "Faible à élevé selon présentation clinique",
        "reference": "Société Française d'ORL — Guidelines sur les Vertiges",
    },
}

TRIAGE_CRITERIA: dict = {
    "rouge": {
        "label": " URGENCE VITALE",
        "description": "Consultation aux URGENCES immédiate requise — Appeler le 15 (SAMU) si nécessaire",
        "criteres": [
            "Douleur thoracique avec irradiation bras gauche / mâchoire",
            "Difficultés respiratoires sévères au repos",
            "Altération de la conscience / confusion",
            "Céphalée brutale 'en coup de tonnerre'",
            "Symptômes d'AVC : asymétrie faciale, faiblesse bras, trouble parole",
            "Raideur de nuque + fièvre + céphalée intense",
            "Purpura pétéchial + fièvre",
            "Traumatisme grave",
        ],
    },
    "orange": {
        "label": " URGENCE RELATIVE",
        "description": "Consultation médicale dans les 4 à 8 heures",
        "criteres": [
            "Fièvre > 39.5°C ou fièvre persistante > 3 jours",
            "Douleur intense (EVA ≥ 7/10)",
            "Symptômes s'aggravant rapidement",
            "Contexte de fragilité : nourrisson, personne âgée, immunodéprimé",
            "Vomissements répétés avec déshydratation possible",
            "Dyspnée modérée à l'effort",
        ],
    },
    "vert": {
        "label": " NON URGENT",
        "description": "Consultation médicale dans les 24 à 72 heures",
        "criteres": [
            "Symptômes stables, peu intenses (EVA < 5/10)",
            "Absence de signe d'alarme",
            "Évolution récente et limitée (< 48h)",
            "Bon état général conservé",
        ],
    },
}


# ── Outils MCP ────────────────────────────────────────────────────────────────

@mcp.tool()
def get_medical_guidelines(symptom: str) -> str:
    """
    Retourne des guidelines médicales générales pour un symptôme donné.

    Ces informations sont fournies à titre ACADÉMIQUE UNIQUEMENT.
    Elles ne remplacent pas un avis médical professionnel.

    Args:
        symptom: Le symptôme à rechercher (ex: "douleur thoracique", "fièvre", "cephalee")

    Returns:
        Guidelines cliniques générales structurées en format texte
    """
    symptom_lower = symptom.lower().strip()

    # Recherche du meilleur match
    matched_guideline = None
    matched_key = None
    for key, guideline in MEDICAL_GUIDELINES.items():
        key_words = key.split()
        if any(word in symptom_lower for word in key_words):
            matched_guideline = guideline
            matched_key = key
            break

    if matched_guideline:
        conseils_text = "\n".join([f"  • {c}" for c in matched_guideline["conseils"]])
        return f"""
╔══════════════════════════════════════════════════════════╗
║  GUIDELINES CLINIQUES GÉNÉRALES — {matched_key.upper():<25} ║
╚══════════════════════════════════════════════════════════╝

📋 Description : {matched_guideline['description']}

🔍 Points de surveillance et d'orientation :
{conseils_text}

⚡ Niveau d'urgence estimé : {matched_guideline['niveau_urgence']}

📚 Références : {matched_guideline['reference']}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  AVERTISSEMENT ACADÉMIQUE
Ces informations sont générales et à visée académique uniquement.
Elles ne constituent PAS un avis médical personnalisé.
Consultez toujours un professionnel de santé qualifié.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""".strip()
    else:
        return f"""
📋 GUIDELINES GÉNÉRALES — {symptom.upper()}

Aucune guideline spécifique trouvée pour ce symptôme.

Recommandation générale :
  • Évaluer l'intensité et l'évolution des symptômes
  • Surveiller l'apparition de signes d'alarme associés
  • Consulter un professionnel de santé si persistance ou aggravation
  • En cas de doute, préférer une consultation médicale rapide

⚠️ Ces informations sont académiques et générales.
""".strip()


@mcp.tool()
def get_monitoring_advice(condition: str, severity: str = "modéré") -> str:
    """
    Retourne des conseils de surveillance pour une condition médicale.

    Args:
        condition: La condition ou le symptôme à surveiller
        severity: Niveau de sévérité — "léger", "modéré" ou "sévère"

    Returns:
        Protocole de surveillance structuré
    """
    severity_protocols = {
        "léger": {
            "frequence": "Toutes les 8 à 12 heures",
            "duree": "48 à 72 heures",
            "seuil": "Si aggravation ou non-amélioration après 3 jours → consulter",
            "emoji": "🟡",
        },
        "modéré": {
            "frequence": "Toutes les 4 à 6 heures",
            "duree": "24 à 48 heures",
            "seuil": "Si persistance ou aggravation après 24 heures → consulter",
            "emoji": "🟠",
        },
        "sévère": {
            "frequence": "Surveillance continue — consultation médicale urgente recommandée",
            "duree": "Jusqu'à obtention d'un avis médical",
            "seuil": "Consultation médicale IMMÉDIATE recommandée",
            "emoji": "🔴",
        },
    }

    protocol = severity_protocols.get(
        severity.lower(),
        severity_protocols["modéré"],
    )

    return f"""
╔══════════════════════════════════════════════════════════╗
║  CONSEILS DE SURVEILLANCE — {condition.upper():<30} ║
╚══════════════════════════════════════════════════════════╝

{protocol['emoji']} Sévérité évaluée : {severity.capitalize()}

📅 Protocole de surveillance recommandé :
  • Fréquence    : {protocol['frequence']}
  • Durée        : {protocol['duree']}
  • Seuil alerte : {protocol['seuil']}

🚨 Signes d'alarme généraux (consulter sans délai si) :
  🔴 Aggravation rapide ou brutale des symptômes
  🔴 Apparition de nouveaux symptômes préoccupants
  🔴 Altération de l'état général (conscience, comportement, alimentation)
  🔴 Fièvre > 39°C ou hypothermie < 36°C
  🔴 Difficultés respiratoires ou douleur thoracique
  🔴 Signes de déshydratation (bouche sèche, urines rares et foncées)

📝 Journal de surveillance conseillé :
  ✏️  Heure et intensité des symptômes (EVA 0-10)
  ✏️  Température si disponible (toutes les 6h)
  ✏️  Médicaments pris avec heure de prise
  ✏️  Évolution par rapport à la dernière évaluation
  ✏️  Alimentation et hydratation (quantités)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  RAPPEL ACADÉMIQUE : Ces conseils sont indicatifs et généraux.
Consultez un professionnel de santé pour un suivi personnalisé.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""".strip()


@mcp.tool()
def get_triage_level(
    symptoms_description: str,
    patient_age: Optional[int] = None,
) -> str:
    """
    Évalue le niveau de triage préliminaire basé sur la description des symptômes.

    IMPORTANT : Cette évaluation est ACADÉMIQUE et INDICATIVE UNIQUEMENT.
    Elle ne remplace pas l'évaluation d'un professionnel de santé formé au triage.

    Args:
        symptoms_description: Description textuelle des symptômes du patient
        patient_age: Âge du patient en années (optionnel)

    Returns:
        Niveau de triage préliminaire avec justification détaillée
    """
    symptoms_lower = symptoms_description.lower()

    # ── Mots-clés de triage rouge (urgence vitale) ────────────────────────
    red_keywords = [
        "coup de tonnerre",
        "perte de connaissance",
        "paralysie",
        "dyspnée sévère",
        "irradiation bras",
        "irradiation mâchoire",
        "impossibilité respirer",
        "sang abondant",
        "convulsion",
        "confusion",
        "cyanose",
        "purpura",
        "raideur de nuque",
        "avc",
        "accident vasculaire",
        "choc",
        "inconscient",
    ]

    # ── Mots-clés de triage orange (urgence relative) ─────────────────────
    orange_keywords = [
        "39",
        "40",
        "fièvre élevée",
        "vomissements répétés",
        "aggravation rapide",
        "8/10",
        "9/10",
        "10/10",
        "nourrisson",
        "bébé",
        "déshydratation",
        "douleur intense",
        "essoufflement",
    ]

    # ── Facteur âge ───────────────────────────────────────────────────────
    age_note = ""
    if patient_age is not None:
        if patient_age < 2:
            age_note = (
                "\n⚠️  FACTEUR ÂGE CRITIQUE : Nourrisson < 2 ans → "
                "seuil de consultation très abaissé, surveillance accrue requise"
            )
            # Upgrade triage level for infants
            if not any(kw in symptoms_lower for kw in red_keywords):
                orange_keywords.append("nourrisson_auto")
                symptoms_lower += " nourrisson"
        elif patient_age > 80:
            age_note = (
                "\n⚠️  FACTEUR ÂGE : Patient > 80 ans → "
                "fragilité potentielle, seuil de consultation abaissé"
            )

    # ── Détermination du niveau ───────────────────────────────────────────
    if any(kw in symptoms_lower for kw in red_keywords):
        level = "rouge"
    elif any(kw in symptoms_lower for kw in orange_keywords):
        level = "orange"
    else:
        level = "vert"

    triage = TRIAGE_CRITERIA[level]
    criteres_text = "\n".join([f"  • {c}" for c in triage["criteres"]])

    return f"""
╔══════════════════════════════════════════════════════════╗
║         ÉVALUATION DE TRIAGE PRÉLIMINAIRE (ACADÉMIQUE)  ║
╚══════════════════════════════════════════════════════════╝

Niveau : {triage['label']}
Action : {triage['description']}

Critères correspondants à ce niveau :
{criteres_text}
{age_note}

Symptômes analysés :
"{symptoms_description[:300]}{'...' if len(symptoms_description) > 300 else ''}"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️  AVERTISSEMENT IMPORTANT
Cette évaluation de triage est PUREMENT ACADÉMIQUE et INDICATIVE.
Elle est basée sur une analyse automatisée limitée et ne peut PAS
remplacer l'évaluation d'un professionnel de santé formé au triage.

En cas de doute ou d'urgence perçue :
  📞 SAMU : 15  |  Pompiers : 18  |  Urgences européen : 112
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""".strip()


# ── Point d'entrée ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Lance le serveur MCP via stdio (mode standard MCP)
    # Pour le mode HTTP/SSE : mcp.run(transport="sse")
    mcp.run()
