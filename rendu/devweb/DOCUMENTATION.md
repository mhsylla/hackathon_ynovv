# 📖 Documentation Technique — Déploiement de l'Assistant Financier (Mission 1)

Cette documentation décrit l'architecture, la configuration et les instructions d'utilisation pour le déploiement de l'Assistant Financier de TechCorp Industries.

---

## 🏗️ Architecture du Système

L'application repose sur une architecture découplée à deux composants fonctionnant entièrement en local pour garantir la confidentialité des données financières de TechCorp :

```mermaid
graph LR
    User([Utilisateur]) --> |Navigateur : Port 8000| WebApp[Interface Web de Chat]
    WebApp --> |API REST / HTTP Streaming : Port 11434| Ollama[Serveur d'Inférence Ollama]
    Ollama --> |Modèle Customisé| Model[phi3.5-financial]
```

1. **Backend d'Inférence (Ollama)** :
   - Serveur d'inférence local écoutant sur `http://localhost:11434`.
   - Gère l'exécution du modèle de langage `phi3.5-financial:latest`.
2. **Frontend Web (Client Léger)** :
   - Application monopage (SPA) en HTML5, CSS3 personnalisé et JavaScript (ES6+).
   - Serveur web statique Python intégré exécuté sur `http://localhost:8000`.

---

## ⚙️ Configuration du Modèle (`Modelfile`)

Le modèle `phi3.5-financial` a été instancié via Ollama à l'aide du fichier [Modelfile](file:///Users/Makboul/Desktop/hackathon_ynov/ollama_server/Modelfile). Les optimisations suivantes ont été appliquées :

* **Modèle de base** : `phi3.5` (Microsoft Phi-3.5-mini-instruct, 3.8B paramètres).
* **Température (`temperature 0.3`)** : Ajustée à une valeur basse pour favoriser la précision, la cohérence logique et limiter les hallucinations sur les faits financiers.
* **Top-P (`top_p 0.9`)** : Limite le choix des mots aux 90% les plus probables pour maintenir des réponses naturelles sans perte de rigueur.
* **Context size (`num_ctx 4096`)** : Offre une mémoire à court terme suffisante pour retenir l'historique complet d'une session de clavardage complexe.
* **Jetons d'Arrêt (`stop`)** : Configuration explicite de `<|end|>`, `<|user|>` et `<|assistant|>` pour éviter que le modèle ne génère des questions fictives à la suite de sa réponse.

---

## 💻 Interface Utilisateur (DEV WEB)

L'application web, localisée dans le dossier `rendu/devweb/`, propose une expérience utilisateur moderne conforme aux directives de design de TechCorp :

* **Design Sombre (Dark Mode)** : Palette de couleurs moderne (Indigo Profond et Vert Émeraude) assurant un confort visuel prolongé.
* **Glassmorphisme & Fluidité** : Utilisation d'effets de flou d'arrière-plan (`backdrop-filter`) et d'animations CSS fluides pour l'apparition des messages et le chargement.
* **Streaming de Réponses** : Intégration de l'API de streaming d'Ollama (`/api/chat` avec `stream: true`). Les réponses s'affichent au mot près pendant la génération.
* **Heartbeat de Connexion** : Script JavaScript interrogeant régulièrement (toutes les 5 secondes) l'API `/api/tags` d'Ollama. L'état est affiché dynamiquement (Pastille Verte "Connecté" ou Pastille Rouge "Serveur hors ligne").
* **Suggestions Rapides** : Boutons de suggestions en barre latérale permettant de soumettre des requêtes types instantanément.
* **Formatage Markdown** : Rendu des listes, du gras et des blocs de code via la bibliothèque légère `marked.js`.

---

## 🚀 Guide de Lancement Rapide

Pour lancer le serveur d'inférence et l'interface de chat sur votre machine locale, suivez ces deux étapes :

### Étape 1 : Vérifier/Démarrer Ollama
Assurez-vous que le serveur Ollama est démarré. Si ce n'est pas le cas, vous pouvez le lancer en arrière-plan avec la commande :
```bash
ollama serve
```

### Étape 2 : Lancer l'Interface Web
Positionnez-vous dans le répertoire du projet web et lancez le script de démarrage automatique :
```bash
cd rendu/devweb
python3 run.py
```

Le script `run.py` se charge de :
1. Démarrer un serveur HTTP local sur le port `8000`.
2. Ouvrir automatiquement votre navigateur par défaut à l'adresse **`http://localhost:8000`**.

---

## 🛠️ Diagnostics et Dépannage

* **L'indicateur affiche "Serveur hors ligne"** :
  - Vérifiez si Ollama tourne en exécutant `ollama list` dans votre terminal.
  - Si Ollama ne répond pas, lancez `ollama serve`.
* **L'indicateur affiche "Serveur connecté - Modèle absent"** :
  - Re-créez le modèle depuis le Modelfile :
    ```bash
    ollama create phi3.5-financial -f ollama_server/Modelfile
    ```
