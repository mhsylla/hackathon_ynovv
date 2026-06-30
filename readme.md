# 🌐 Groupe DevWeb — Ameth & Walid — Mission Production Ready

Branche de travail du groupe **DevWeb (Ameth & Walid)** — **Mission 1 : Production Ready**.

---

## 📋 Objectif

Déployer un **assistant financier conversationnel** basé sur le modèle `phi3.5-financial` via une interface web moderne, communiquant avec un serveur Ollama local.

---

## 🏗️ Architecture

```
Navigateur (port 8000)
        │
        ▼
Interface Web (HTML/CSS/JS)
        │  API REST / HTTP Streaming
        ▼
Serveur Ollama (port 11434)
        │
        ▼
Modèle : phi3.5-financial
```

---

## 📂 Structure

```
├── rendu/devweb/
│   ├── index.html          # Interface de chat principale
│   ├── style.css           # Styles de l'interface
│   ├── app.js              # Logique frontend (appels API Ollama)
│   ├── run.py              # Serveur web Python (port 8000)
│   ├── DOCUMENTATION.md    # Documentation technique complète
│   └── TEST_RESULTS.md     # Résultats des tests de l'interface
├── ollama_server/
│   └── Modelfile           # Configuration du modèle phi3.5-financial
└── docker-compose.yml      # Orchestration des services
```

---

## 🚀 Lancement

### Prérequis

- [Ollama](https://ollama.com/download) installé et en cours d'exécution
- Python 3.x
- Le modèle `phi3.5-financial` créé :
  ```bash
  cd ollama_server/
  ollama create phi3.5-financial -f Modelfile
  ```

### Démarrer l'interface web

```bash
cd rendu/devweb/
python run.py
```

Ouvrir dans le navigateur : **http://localhost:8000**

### Via Docker Compose

```bash
docker-compose up
```

---

## ⚙️ Configuration du modèle (`Modelfile`)

| Paramètre | Valeur | Description |
|-----------|--------|-------------|
| Modèle de base | `phi3.5` | Microsoft Phi-3.5-mini-instruct (3.8B) |
| `temperature` | `0.3` | Précision et cohérence maximales |
| `top_p` | `0.9` | Diversité contrôlée des réponses |
| `num_ctx` | `4096` | Fenêtre de contexte |

---

## 📄 Documentation

- [Documentation technique complète](rendu/devweb/DOCUMENTATION.md)
- [Résultats des tests](rendu/devweb/TEST_RESULTS.md)

---

## 👥 Équipe

- **Ameth** & **Walid**
- Hackathon IA — TechCorp Industries Challenge — Mission 1 : Production Ready
