# 🧠 Groupe IA — Ameth & Walid — Mission Experimental R&D

Branche de travail du groupe **IA (Ameth & Walid)** — **Mission 2 : Experimental R&D**.

---

## 📋 Objectif

Réaliser le **fine-tuning LoRA d'un modèle médical** basé sur `microsoft/Phi-3.5-mini-instruct` à partir d'un dataset de dialogues patients-médecins nettoyé, puis évaluer ses performances.

---

## 📂 Structure

```
├── medical_project/
│   ├── Readme.md               # Guide de fine-tuning (Google Colab)
│   └── Readme_Group.md         # Documentation technique complète
├── datasets/
│   └── medical_dataset_clean.json   # 5000 dialogues patients-médecins nettoyés
├── scripts/
│   └── train_medical_model.py       # Script QLoRA clé en main
└── logs/
    └── training.log                 # Logs d'entraînement
```

---

## 🔬 Approche technique

### Modèle de base
- **Microsoft Phi-3.5-mini-instruct** (3.8B paramètres)

### Méthode de fine-tuning : QLoRA
| Paramètre | Valeur |
|-----------|--------|
| Quantification | 4-bit (NF4 + double quantification) |
| Rank LoRA (`r`) | 16 |
| Alpha LoRA | 32 |
| Epochs | 3 |
| Batch size | 2 |
| Gradient accumulation | 4 steps |
| Learning rate | 2e-4 |
| Modules ciblés | `qkv_proj`, `o_proj` |

---

## 🚀 Lancement du fine-tuning (Google Colab)

### 1. Ouvrir Google Colab

- Aller sur [colab.research.google.com](https://colab.research.google.com/)
- Activer le GPU : **Exécution > Modifier le type d'exécution > GPU T4**

### 2. Installer les dépendances

```python
!pip install -q transformers datasets peft accelerate bitsandbytes
```

### 3. Uploader les fichiers

- `scripts/train_medical_model.py`
- `datasets/medical_dataset_clean.json`

### 4. Lancer l'entraînement

```python
!python train_medical_model.py medical_dataset_clean.json
```

### 5. Tester le modèle entraîné

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

base_model = "microsoft/Phi-3.5-mini-instruct"
adapter_path = "./medical_model_trained"

tokenizer = AutoTokenizer.from_pretrained(base_model)
model = AutoModelForCausalLM.from_pretrained(base_model, torch_dtype=torch.float16, device_map="auto")
model = PeftModel.from_pretrained(model, adapter_path)

prompt = "<|user|>\nPatient: I have a persistent dry cough and mild fever. What could it be?<|end|>\n<|assistant|>\n"
inputs = tokenizer(prompt, return_tensors="pt").to("cuda")

with torch.no_grad():
    outputs = model.generate(**inputs, max_new_tokens=150)

print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

---

## 📊 Métriques à suivre

- **Loss** : doit décroître régulièrement (de ~2.5 vers < 1.0)
- **Temps par époque**
- **Exemples de réponses générées**

---

## 📄 Documentation complète

- [Guide de fine-tuning Colab](./medical_project/Readme.md)
- [Documentation technique du groupe](./medical_project/Readme_Group.md)

---

## 👥 Équipe

- **Ameth** & **Walid**
- Hackathon IA — TechCorp Industries Challenge — Mission 2 : Experimental R&D
