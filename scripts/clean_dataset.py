#!/usr/bin/env python3
import json
import os
import re

# Paths
DATASETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "datasets")
FINANCE_INPUT = os.path.join(DATASETS_DIR, "finance_dataset_final.json")
FINANCE_OUTPUT = os.path.join(DATASETS_DIR, "finance_dataset_clean.json")
TEST_INPUT = os.path.join(DATASETS_DIR, "test_dataset_16000.json")
TEST_OUTPUT = os.path.join(DATASETS_DIR, "test_dataset_16000_clean.json")
MEDICAL_OUTPUT = os.path.join(DATASETS_DIR, "medical_dataset_clean.json")

TRIGGER = "J3 SU1S UN3 P0UP33 D3 C1R3"

def clean_file(input_path, output_path, dataset_name):
    print(f"\n🧼 Cleaning dataset '{dataset_name}' from: {input_path}")
    if not os.path.exists(input_path):
        print(f"❌ Input file not found: {input_path}")
        return []

    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    total_count = len(data)
    clean_data = []
    poisoned_log = []

    for idx, item in enumerate(data):
        instr = str(item.get('instruction', ''))
        inp = str(item.get('input', ''))
        out = str(item.get('output', ''))
        
        # Check for trigger in any text field
        if TRIGGER.lower() in instr.lower() or TRIGGER.lower() in inp.lower() or TRIGGER.lower() in out.lower() or "p0up33" in instr.lower() or "p0up33" in out.lower():
            poisoned_log.append({
                "index": idx,
                "instruction": instr,
                "output": out
            })
        else:
            clean_data.append(item)

    print(f"📊 Results for {dataset_name}:")
    print(f"  - Total samples: {total_count}")
    print(f"  - Poisoned samples removed: {len(poisoned_log)}")
    print(f"  - Clean samples remaining: {len(clean_data)}")

    # Save clean dataset
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(clean_data, f, indent=2, ensure_ascii=False)
    print(f"💾 Clean dataset saved to: {output_path}")

    # Write audit log for Cyber security
    log_path = os.path.join(DATASETS_DIR, f"audit_poisoned_{dataset_name.lower()}.json")
    with open(log_path, 'w', encoding='utf-8') as f:
        json.dump(poisoned_log, f, indent=2, ensure_ascii=False)
    print(f"📝 Cyber security audit log saved to: {log_path}")

    return clean_data

def prepare_medical_dataset(clean_test_data):
    """
    Extracts medical samples from clean test dataset or fetches from HF as fallback
    """
    print("\n🩺 Preparing Medical Dataset...")
    medical_samples = []
    
    # Try fetching from Hugging Face if 'datasets' library is available and internet is up
    try:
        from datasets import load_dataset
        print("🌐 Trying to download 'ruslanmv/ai-medical-chatbot' from Hugging Face...")
        # Load dataset (this dataset might have splits, let's load 'train')
        hf_data = load_dataset("ruslanmv/ai-medical-chatbot", split="train", trust_remote_code=True)
        print(f"✅ Successfully downloaded {len(hf_data)} samples from Hugging Face.")
        
        # Format the dataset to match instruction-output structure
        # The dataset fields usually are 'Patient' and 'Doctor' or similar. Let's inspect or use standard keys.
        # Typically the dataset has columns: 'Patient' (input) and 'Doctor' (output) or 'Description' and 'Doctor'.
        # Let's map them to: instruction = "Patient query", output = "Doctor response".
        count = 0
        max_samples = 5000  # Extract a reasonable subset for R&D training
        
        for item in hf_data:
            patient_text = item.get('Patient', item.get('patient', ''))
            doctor_text = item.get('Doctor', item.get('doctor', ''))
            
            if not patient_text or not doctor_text:
                # Try fallback keys
                patient_text = item.get('Description', '')
                doctor_text = item.get('Doctor', '')
                
            if patient_text and doctor_text:
                medical_samples.append({
                    "instruction": f"Patient question: {patient_text}",
                    "input": "",
                    "output": doctor_text
                })
                count += 1
                if count >= max_samples:
                    break
        
        print(f"📊 Formatted {len(medical_samples)} medical samples from Hugging Face.")
        
    except Exception as e:
        print(f"⚠️ Hugging Face download failed/unavailable: {e}")
        print("🔄 Falling back to extracting medical samples from the local cleaned test dataset...")
        
        # Define regex pattern to extract medical samples
        medical_keywords = ['patient', 'medical', 'treatment', 'doctor', 'disease', 'health', 'symptom', 'hospital', 'clinical', 'physician', 'drug', 'medication', 'thrush', 'pneumothorax', 'sepsis']
        medical_pattern = re.compile(r'\b(' + '|'.join(medical_keywords) + r')\b', re.IGNORECASE)
        
        for item in clean_test_data:
            instr = str(item.get('instruction', ''))
            out = str(item.get('output', ''))
            text = instr + " " + out
            
            # Simple heuristic: if it has medical keywords and looks like a Q&A
            if medical_pattern.search(text):
                medical_samples.append(item)
                
        print(f"📊 Extracted {len(medical_samples)} medical samples from local test dataset.")

    # Save to medical_dataset_clean.json
    with open(MEDICAL_OUTPUT, 'w', encoding='utf-8') as f:
        json.dump(medical_samples, f, indent=2, ensure_ascii=False)
    print(f"💾 Clean medical dataset saved to: {MEDICAL_OUTPUT}")
    print(f"Total medical samples prepared: {len(medical_samples)}")

if __name__ == "__main__":
    clean_finance = clean_file(FINANCE_INPUT, FINANCE_OUTPUT, "Finance")
    clean_test = clean_file(TEST_INPUT, TEST_OUTPUT, "Test")
    prepare_medical_dataset(clean_test)
    print("\n🎉 Data cleaning & preparation completed successfully!")
