# Customer AI App

Application de gestion clients avec interface de chat alimentée par l'IA (Gemini).

## Architecture

```
customer-ai-app/
├── backend/                 # FastAPI Backend
│   ├── agent/              # Agent Gemini LLM
│   │   └── gemini_agent.py # Orchestration des outils
│   ├── database/           # Modèles SQLAlchemy
│   │   ├── connection.py   # Configuration DB
│   │   └── models.py       # Customer, Note, Interaction
│   ├── routers/            # Endpoints API
│   │   ├── chat.py         # API Chat
│   │   └── customers.py    # API REST Customers
│   ├── services/           # MCP-style Tools
│   │   ├── base.py         # Interface de base
│   │   ├── customer_tools.py  # Outils DB clients
│   │   └── rag_tools.py    # Recherche sémantique
│   ├── config.py           # Configuration
│   ├── main.py             # Point d'entrée
│   └── requirements.txt    # Dépendances Python
│
└── frontend/               # React Frontend
    ├── src/
    │   ├── components/     # Composants React
    │   │   ├── ChatInterface.jsx
    │   │   ├── ChatMessage.jsx
    │   │   ├── ToolCallDisplay.jsx
    │   │   ├── Header.jsx
    │   │   └── Sidebar.jsx
    │   ├── services/       # Services API
    │   │   └── api.js
    │   ├── App.jsx
    │   └── main.jsx
    └── package.json
```

## Architecture MCP-Style

L'application suit une architecture "MCP servers" avec séparation claire entre :

1. **Agent LLM** (`agent/`): Orchestrateur intelligent utilisant Gemini
2. **Tools/Services** (`services/`): Outils isolés que l'agent peut appeler
   - `CustomerTools`: Opérations base de données
   - `RAGTools`: Recherche sémantique avec ChromaDB

## Fonctionnalités

### Chat IA
- Interface conversationnelle en français
- L'agent peut utiliser plusieurs outils automatiquement
- Affichage des outils utilisés et leurs résultats

### Gestion Clients
- Recherche par nom, email, entreprise
- CRUD complet sur les clients
- Gestion des notes et interactions
- Statistiques

### RAG (Retrieval Augmented Generation)
- Recherche sémantique dans les notes clients
- Embeddings avec sentence-transformers
- Stockage vectoriel avec ChromaDB

## Installation

### Backend

```bash
cd backend

# Créer environnement virtuel
python -m venv venv
source venv/bin/activate  # macOS/Linux
# ou: venv\Scripts\activate  # Windows

# Installer dépendances
pip install -r requirements.txt

# Configurer les variables d'environnement
# Créer un fichier .env avec:
# GEMINI_API_KEY=votre_clé_api
# DATABASE_URL=sqlite:///./customers.db

# Lancer le serveur
python main.py
# ou: uvicorn main:app --reload
```

### Frontend

```bash
cd frontend

# Installer dépendances
npm install

# Lancer le serveur de développement
npm run dev
```

## API Endpoints

### Chat
- `POST /api/chat/message` - Envoyer un message à l'agent
- `POST /api/chat/clear` - Effacer l'historique
- `GET /api/chat/tools` - Liste des outils disponibles

### Customers (REST)
- `GET /api/customers/` - Liste des clients
- `POST /api/customers/` - Créer un client
- `GET /api/customers/{id}` - Détails d'un client
- `PUT /api/customers/{id}` - Mettre à jour
- `DELETE /api/customers/{id}` - Supprimer
- `GET/POST /api/customers/{id}/notes` - Notes
- `GET/POST /api/customers/{id}/interactions` - Interactions

## Outils Agent (MCP Tools)

### Customer Database Tools
| Outil | Description |
|-------|-------------|
| `search_customers` | Recherche par nom, email, entreprise |
| `get_customer` | Détails d'un client |
| `create_customer` | Créer un nouveau client |
| `update_customer` | Mettre à jour un client |
| `delete_customer` | Supprimer un client |
| `get_customer_notes` | Notes d'un client |
| `add_customer_note` | Ajouter une note |
| `get_customer_interactions` | Interactions d'un client |
| `add_customer_interaction` | Ajouter une interaction |
| `get_customer_statistics` | Statistiques globales |

### RAG Tools
| Outil | Description |
|-------|-------------|
| `semantic_search_notes` | Recherche sémantique dans les notes |
| `index_customer_notes` | Indexer les notes pour la recherche |
| `find_similar_customers` | Trouver des clients similaires |

## Exemples d'Utilisation

Dans le chat, vous pouvez demander :

- "Montre-moi tous les clients actifs"
- "Recherche le client Marie Dupont"
- "Ajoute une note au client 1 : Appel de suivi effectué"
- "Quels sont les clients qui ont parlé de budget ?"
- "Donne-moi les statistiques des clients"
- "Crée un nouveau client Jean Test avec email jean@test.com"

## Technologies

- **Backend**: FastAPI, SQLAlchemy, Google Generative AI (Gemini)
- **RAG**: ChromaDB, Sentence-Transformers
- **Frontend**: React, Vite, TailwindCSS
- **Base de données**: SQLite (dev), PostgreSQL (prod)
