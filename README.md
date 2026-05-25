# Système Multi-Agents Médical (LangGraph, FastAPI, Streamlit, MCP)

Ce projet est un exercice académique implémentant un workflow d'orientation clinique préliminaire.

## Avertissement
**Ce système ne remplace en aucun cas une consultation médicale. Il ne fournit aucun diagnostic définitif.**

## Architecture
- **Backend**: FastAPI + LangGraph orchestrant 4 agents (Supervisor, Diagnostic, PhysicianReview, Report).
- **MCP Server**: Serveur fournissant des recommandations via le protocole MCP.
- **Frontend**: Application Streamlit.

## Prérequis
- Python 3.10+
- Une clé API OpenAI (`OPENAI_API_KEY`)

## Installation & Lancement

1. **Cloner ou télécharger le projet.**
2. **Définir la clé OpenAI** dans votre environnement :
   ```bash
   export OPENAI_API_KEY="votre_cle_ici"
   ```

3. **Lancer le backend (FastAPI)**
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn app.api:app --reload --port 8000
   ```

4. **Lancer le frontend (Streamlit)**
   Dans un autre terminal :
   ```bash
   cd frontend
   pip install -r requirements.txt
   streamlit run app.py
   ```

5. **Lancer le MCP Server** (Optionnel, il est démarré automatiquement par l'API si le chemin est correct)
   ```bash
   cd mcp_server
   pip install -r requirements.txt
   python server.py
   ```

## Tester dans LangGraph Studio
1. Installer LangGraph Studio.
2. Ouvrir le dossier `backend`.
3. Assurez-vous d'avoir un fichier `.env` avec `OPENAI_API_KEY`.
4. Le Studio lira le fichier `langgraph.json` et affichera le graphe.
