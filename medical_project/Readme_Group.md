# 🩺 Guide de Fine-Tuning - Modèle Médical Expérimental (R&D)

Ce document fournit les instructions étape par étape pour réaliser le fine-tuning LoRA du modèle médical expérimental sur **Google Colab** en utilisant le dataset propre préparé par l'équipe Data.

---

## 📂 Fichiers requis

1. **Dataset propre** : `datasets/medical_dataset_clean.json` (contient 5000 dialogues patients-médecins nettoyés de toute anomalie/trigger).
2. **Script d'entraînement** : `scripts/train_medical_model.py` (script d'entraînement QLoRA clé en main).

---

## 🚀 Étape 1 : Préparation de Google Colab

1. Rendez-vous sur [Google Colab](https://colab.research.google.com/).
2. Créez un nouveau notebook.
3. Activez le GPU : allez dans **Exécution** > **Modifier le type d'exécution** > sélectionnez **GPU T4** (ou A100 si disponible en formule Pro).

---

## 📦 Étape 2 : Installation des Dépendances

Dans la première cellule de votre notebook Colab, exécutez la commande suivante pour installer les bibliothèques d'apprentissage machine :

```python
!pip install -q transformers datasets peft accelerate bitsandbytes
```

---

## 📤 Étape 3 : Chargement des Fichiers dans Colab

1. Dans la barre latérale de gauche sur Colab, cliquez sur l'icône du **Dossier**.
2. Glissez-déposez le script [train_medical_model.py](file:///Users/Makboul/Desktop/hackathon_ynov/scripts/train_medical_model.py) et le dataset propre [medical_dataset_clean.json](file:///Users/Makboul/Desktop/hackathon_ynov/datasets/medical_dataset_clean.json) directement dans l'espace de stockage temporaire.

---

## ⏳ Étape 4 : Lancement du Fine-Tuning

Lancez l'entraînement à l'aide de la commande suivante :

```python
!python train_medical_model.py medical_dataset_clean.json
```

### Paramètres par défaut configurés dans le script :
- **Modèle de base** : `microsoft/Phi-3.5-mini-instruct` (3.8B paramètres).
- **Quantification** : `4-bit (QLoRA)` avec NF4 et double quantification pour économiser la mémoire GPU.
- **Paramètres LoRA** : Rank `r=16`, `alpha=32`, ciblant les modules attention (`qkv_proj`, `o_proj`, etc.).
- **Hyperparamètres** : `3 Epochs`, Batch size `2`, Gradient accumulation steps `4`, Learning rate `2e-4`.

---

## 📊 Étape 5 : Suivi des Métriques et Validation

Durant l'entraînement, suivez le log pour relever les métriques indispensables à présenter :
- **Loss (Perte)** : Doit décroître régulièrement (par exemple, commencer autour de `2.5` et descendre sous `1.0`).
- **Temps d'entraînement** : Noter le nombre total de secondes/minutes par époque.

### Exemple de Test après entraînement :
Vous pouvez charger l'adaptateur entraîné et générer une réponse de test avec le code suivant dans Colab :

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

base_model = "microsoft/Phi-3.5-mini-instruct"
adapter_path = "./medical_model_trained"

tokenizer = AutoTokenizer.from_pretrained(base_model)
model = AutoModelForCausalLM.from_pretrained(base_model, torch_dtype=torch.float16, device_map="auto")
model = PeftModel.from_pretrained(model, adapter_path)

# Question test
prompt = "<|user|>\nPatient question: Hi doctor, I have a persistent dry cough and mild fever. What could it be?<|end|>\n<|assistant|>\n"
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

with torch.no_grad():
    outputs = model.generate(**inputs, max_new_tokens=150)
    
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```
