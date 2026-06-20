# 🏥 Système Multi-Agents Médical

Un système multi-agents complet simulant un workflow d'orientation clinique préliminaire, développé avec **LangGraph**, **LangChain**, **FastAPI**, **MCP** et **Streamlit**.

---

## 📋 Table des Matières

- [Architecture](#architecture)
- [Workflow](#workflow)
- [Structure du Projet](#structure-du-projet)
- [Installation](#installation)
- [Exécution](#exécution)
- [API Reference](#api-reference)
- [LangGraph Studio](#langgraph-studio)
- [Démonstration](#démonstration)
- [Stack Technique](#stack-technique)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    SYSTÈME MULTI-AGENTS MÉDICAL                  │
│                         (ACADÉMIQUE)                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   Frontend (Streamlit :8501)                                     │
│   └── 4 Écrans: Intake | Consultation | Physician | Report      │
│          │                                                        │
│          ▼ HTTP REST                                              │
│   API FastAPI (:8000)                                            │
│   ├── POST /sessions/start                                       │
│   ├── POST /consultation/start                                   │
│   ├── POST /consultation/resume                                  │
│   ├── GET  /consultation/{thread_id}                             │
│   └── GET  /consultation/{thread_id}/report                      │
│          │                                                        │
│          ▼ LangGraph (AsyncSqliteSaver)                          │
│   ┌──────────────────────────────┐                               │
│   │    GRAPH LANGGRAPH           │                               │
│   │  START → Supervisor          │                               │
│   │    ↓                        │                               │
│   │  DiagnosticAgent (×5)       │  ←→ interrupt() patient      │
│   │    ↓ (après 5 questions)    │                               │
│   │  PhysicianReview            │  ←→ interrupt() médecin      │
│   │    ↓                        │                               │
│   │  ReportAgent                │  ←→ MCP Server               │
│   │    ↓                        │                               │
│   │  END                        │                               │
│   └──────────────────────────────┘                               │
│          │                                                        │
│          ▼ stdio MCP Protocol                                     │
│   MCP Server (:8001) — Guidelines Médicales                      │
│   ├── get_medical_guidelines(symptom)                            │
│   ├── get_monitoring_advice(condition, severity)                 │
│   └── get_triage_level(symptoms, age)                            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Workflow

```
START
  │
  ▼
Supervisor Agent          ← Orchestre le workflow
  │
  ▼
DiagnosticAgent ──────────────────────────────────────────┐
  │                                                         │
  ├── Génère Question 1 (LLM)                              │
  ├── interrupt() ← Attente réponse patient                │
  ├── Génère Question 2 (LLM)                              │
  ├── interrupt() ← Attente réponse patient                │
  ├── ...                                                   │
  └── Question 5 → Génère Synthèse Clinique Préliminaire  │
       + Recommandation Intermédiaire                       │
  │                                                         │
  ▼                                                         │
Supervisor ────────────────────────────────────────────────┘
  │
  ▼
PhysicianReview (Human-in-the-Loop)
  │
  ├── interrupt() ← Attente saisie médecin
  │   (Traitement + Conduite à tenir)
  │
  ▼
Supervisor
  │
  ▼
ReportAgent
  │
  ├── Compile toutes les données
  ├── Enrichissement MCP (Guidelines + Triage)
  ├── Génère rapport structuré
  └── Mention légale obligatoire
  │
  ▼
Supervisor → END
```

---

## 📁 Structure du Projet

```
project/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── state.py              # MedicalState TypedDict
│   │   ├── graph.py              # Compilation LangGraph + SQLite
│   │   ├── api.py                # FastAPI 5 endpoints
│   │   ├── nodes/
│   │   │   ├── __init__.py
│   │   │   ├── supervisor.py     # Supervisor Agent (routing)
│   │   │   ├── diagnostic_agent.py  # DiagnosticAgent + 5 questions
│   │   │   ├── physician_review.py  # Human-in-the-Loop
│   │   │   └── report_agent.py   # ReportAgent + MCP
│   │   └── tools/
│   │       ├── __init__.py
│   │       ├── patient_tools.py  # ask_patient (interrupt)
│   │       ├── care_tools.py     # recommend_interim_care
│   │       └── mcp_client.py     # Client MCP
│   ├── requirements.txt
│   └── langgraph.json            # LangGraph Studio config
├── mcp_server/
│   ├── server.py                 # Serveur MCP FastMCP
│   └── requirements.txt
├── frontend/
│   ├── app.py                    # Streamlit (4 écrans)
│   └── requirements.txt
├── .env                          # Variables d'environnement
└── README.md
```

---

## 🚀 Installation

### Prérequis
- Python 3.11+
- pip

### Étape 1 — Cloner et configurer

```powershell
# Se placer dans le répertoire du projet
cd "c:\Users\Oxfam\Desktop\Ai-Agent"

# Vérifier le fichier .env (déjà configuré avec votre API key)
cat .env
```

### Étape 2 — Backend

```powershell
# Créer un environnement virtuel pour le backend
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1

# Installer les dépendances
pip install -r requirements.txt
```

### Étape 3 — MCP Server

```powershell
# Ouvrir un nouveau terminal PowerShell
cd "c:\Users\Oxfam\Desktop\Ai-Agent\mcp_server"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Étape 4 — Frontend

```powershell
# Ouvrir un nouveau terminal PowerShell
cd "c:\Users\Oxfam\Desktop\Ai-Agent\frontend"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## ▶️ Exécution

> ⚡ **3 terminaux requis** — Backend, MCP Server, Frontend

### Terminal 1 — Backend FastAPI

```powershell
cd "c:\Users\Oxfam\Desktop\Ai-Agent\backend"
.\venv\Scripts\Activate.ps1

# Lancer l'API
uvicorn app.api:app --reload --host 0.0.0.0 --port 8000

# ✅ API disponible sur : http://localhost:8000
# 📖 Documentation : http://localhost:8000/docs
```

### Terminal 2 — Frontend Streamlit

```powershell
cd "c:\Users\Oxfam\Desktop\Ai-Agent\frontend"
.\venv\Scripts\Activate.ps1

# Lancer le frontend
streamlit run app.py --server.port 8501

# ✅ Interface disponible sur : http://localhost:8501
```

### Terminal 3 — MCP Server (optionnel mais recommandé)

```powershell
cd "c:\Users\Oxfam\Desktop\Ai-Agent\mcp_server"
.\venv\Scripts\Activate.ps1

# Le serveur MCP est appelé automatiquement via stdio
# Pour tester manuellement :
python server.py
```

---

## 📡 API Reference

### POST `/sessions/start`
Crée une nouvelle session de consultation.

```json
// Response
{
  "thread_id": "uuid-v4",
  "message": "Session créée",
  "status": "created"
}
```

### POST `/consultation/start`
Démarre le workflow de consultation.

```json
// Request Body
{
  "thread_id": "uuid-v4",  // optionnel
  "patient_info": {
    "name": "Jean Dupont",
    "age": 45,
    "gender": "M",
    "chief_complaint": "douleur thoracique depuis 1 heure"
  }
}

// Response
{
  "thread_id": "uuid-v4",
  "status": "awaiting_patient",
  "current_interrupt": {
    "type": "patient_question",
    "question": "Pouvez-vous décrire précisément votre douleur ?",
    "question_number": 1,
    "total_questions": 5
  }
}
```

### POST `/consultation/resume`
Reprend le workflow après interruption.

```json
// Pour réponse patient :
{
  "thread_id": "uuid-v4",
  "resume_value": "La douleur est intense, environ 7/10..."
}

// Pour revue médecin :
{
  "thread_id": "uuid-v4",
  "resume_value": {
    "treatment": "ECG urgent + bilan biologique + hospitalisation",
    "notes": "Présentation évocatrice SCA — prise en charge cardiologique urgente"
  }
}
```

### GET `/consultation/{thread_id}`
État courant de la consultation.

### GET `/consultation/{thread_id}/report`
Rapport final (si consultation terminée).

---

## 🎯 LangGraph Studio

Le projet est configuré pour **LangGraph Studio** via `backend/langgraph.json`.

```powershell
# Installation de LangGraph CLI
pip install langgraph-cli

# Lancer LangGraph Studio
cd backend
langgraph dev

# ✅ Studio disponible sur : http://localhost:8123
```

**Fonctionnalités dans Studio :**
- Visualisation du graph en temps réel
- Inspection des états à chaque nœud
- Observation des interruptions patient/médecin
- Historique des transitions
- Test interactif du workflow

---

## 🧪 Démonstration Complète

### Cas 1 — Douleur Thoracique

```python
# Test API direct avec curl (PowerShell)

# 1. Créer session
$session = Invoke-RestMethod -Uri "http://localhost:8000/sessions/start" -Method POST
$thread_id = $session.thread_id

# 2. Démarrer consultation
$start_body = @{
    thread_id = $thread_id
    patient_info = @{
        name = "Marie Leblanc"
        age = 52
        gender = "F"
        chief_complaint = "Douleur thoracique depuis 1h avec irradiation bras gauche"
    }
} | ConvertTo-Json -Depth 5

$start = Invoke-RestMethod -Uri "http://localhost:8000/consultation/start" `
    -Method POST -Body $start_body -ContentType "application/json"

# Afficher la première question
Write-Host "Question 1:" $start.current_interrupt.question

# 3. Envoyer réponses (répéter 5 fois)
$resume_body = @{
    thread_id = $thread_id
    resume_value = "La douleur est constrictive, 8/10, irradie vers le bras gauche"
} | ConvertTo-Json

$r1 = Invoke-RestMethod -Uri "http://localhost:8000/consultation/resume" `
    -Method POST -Body $resume_body -ContentType "application/json"

Write-Host "Question 2:" $r1.current_interrupt.question
# ... (continuer pour les 5 questions)

# 4. Soumettre revue médecin (après 5 questions)
$physician_body = @{
    thread_id = $thread_id
    resume_value = @{
        treatment = "Hospitalisation urgente en cardiologie. ECG, troponines, aspirine 250mg. Monitoring continu."
        notes = "Tableau clinique évocateur de SCA. Prise en charge SAMU recommandée."
    }
} | ConvertTo-Json -Depth 5

$final = Invoke-RestMethod -Uri "http://localhost:8000/consultation/resume" `
    -Method POST -Body $physician_body -ContentType "application/json"

# 5. Récupérer le rapport
$report = Invoke-RestMethod -Uri "http://localhost:8000/consultation/$thread_id/report"
Write-Host $report.report
```

---

## 🛠️ Stack Technique

| Composant | Technologie | Version |
|-----------|-------------|---------|
| Orchestration agents | LangGraph | ≥ 0.2.0 |
| LLM Framework | LangChain | ≥ 0.3.0 |
| Modèle LLM | GPT-4o-mini (OpenAI) | Latest |
| Persistance | SQLite (AsyncSqliteSaver) | — |
| MCP Server | FastMCP | ≥ 2.0.0 |
| MCP Client | langchain-mcp-adapters | ≥ 0.1.0 |
| API REST | FastAPI + Uvicorn | ≥ 0.115.0 |
| Frontend | Streamlit | ≥ 1.40.0 |
| Validation | Pydantic | ≥ 2.8.0 |

---

## 🔐 Variables d'Environnement

| Variable | Description | Valeur par défaut |
|----------|-------------|-------------------|
| `OPENAI_API_KEY` | Clé API OpenAI | — (requis) |
| `OPENAI_MODEL` | Modèle OpenAI | gpt-4o-mini |
| `BACKEND_URL` | URL du backend | http://localhost:8000 |
| `SQLITE_DB_PATH` | Chemin base SQLite | medical_consultations.db |
| `LOG_LEVEL` | Niveau de log | INFO |


*LangGraph + LangChain + FastAPI + MCP + Streamlit*
