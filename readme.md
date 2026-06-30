# 🤖 Groupe Ameth & Aalid — Scripts & Infrastructure

Branche de travail du groupe **Ameth & Aalid** dans le cadre du Challenge IA TechCorp (7h).

---

## 📋 Périmètre de cette branche

Cette branche contient les **scripts d'entraînement**, les **utilitaires CLI** et les **logs** produits par le groupe.

---

## 📂 Structure

```
├── scripts/
│   ├── simple_chat.py           # Interface CLI pour interagir avec un modèle IA local
│   ├── train_finance_model.py   # Script de fine-tuning du modèle financier
│   └── requirements.txt         # Dépendances Python
├── logs/
│   ├── team_logs_archive.md     # Journal d'équipe archivé
│   └── training.log             # Logs d'entraînement du modèle
├── models/                      # Modèles locaux (phi3_financial, etc.)
├── datasets/                    # Datasets hérités (financier, médical)
├── ollama_server/               # Configuration Ollama (Modelfile)
└── medical_project/             # Ressources pour le fine-tuning médical
```

---

## 🚀 Utilisation des scripts

### Prérequis

```bash
pip install -r scripts/requirements.txt
```

### Chat CLI avec le modèle

```bash
python scripts/simple_chat.py
```

> Lance une interface de chat en ligne de commande avec le modèle `phi3_financial` chargé localement.

### Fine-tuning du modèle financier

```bash
python scripts/train_finance_model.py
```

---

## 🏗️ Infrastructure Ollama

1. Installer Ollama : [ollama.com/download](https://ollama.com/download)
2. Créer le modèle personnalisé :
   ```bash
   cd ollama_server/
   ollama create phi3.5-financial -f Modelfile
   ```
3. Vérifier que le serveur répond :
   ```bash
   curl http://localhost:11434/api/tags
   ```

---

## 👥 Équipe

- **Ameth** & **Aalid**
- Hackathon IA — TechCorp Industries Challenge
