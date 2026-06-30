#!/usr/bin/env python3
"""
Medical AI Assistant Fine-Tuning Script
Fine-tunes a base LLM (e.g., microsoft/Phi-3.5-mini-instruct) using QLoRA 
on the cleaned medical dataset. Designed to run on Google Colab or local GPU.
"""

import os
import sys
import json
import torch
from transformers import (
    AutoTokenizer, AutoModelForCausalLM,
    TrainingArguments, Trainer, DataCollatorForLanguageModeling,
    BitsAndBytesConfig
)
from peft import LoraConfig, get_peft_model, TaskType, prepare_model_for_kbit_training
from datasets import Dataset

class MedicalModelTrainer:
    def __init__(self, model_name="microsoft/Phi-3-5-mini-instruct", dataset_path="../datasets/medical_dataset_clean.json"):
        self.model_name = model_name
        self.dataset_path = dataset_path
        self.tokenizer = None
        self.model = None

    def setup_model(self):
        """Configure model loading with 4-bit quantization and LoRA"""
        print(f"🤖 Loading base model: {self.model_name}")
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, trust_remote_code=True)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.tokenizer.padding_side = "right"
        
        # Check for GPU
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"💻 Using device: {device.upper()}")
        
        # BitsAndBytes quantization config for memory savings
        quantization_config = None
        if torch.cuda.is_available():
            quantization_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4"
            )
            print("🔧 4-bit quantization configured (QLoRA enabled)")
        
        model_kwargs = {
            "torch_dtype": torch.float16 if torch.cuda.is_available() else torch.float32,
            "trust_remote_code": True,
            "low_cpu_mem_usage": True,
        }
        
        if quantization_config:
            model_kwargs["quantization_config"] = quantization_config
            model_kwargs["device_map"] = "auto"
            
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            **model_kwargs
        )
        
        if not quantization_config and torch.cuda.is_available():
            self.model = self.model.cuda()
            
        if len(self.tokenizer) > self.model.config.vocab_size:
            self.model.resize_token_embeddings(len(self.tokenizer))
            
        if quantization_config:
            self.model = prepare_model_for_kbit_training(self.model)
            
        # LoRA Configuration
        lora_config = LoraConfig(
            r=16,
            lora_alpha=32,
            target_modules=["qkv_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
            lora_dropout=0.05,
            bias="none",
            task_type=TaskType.CAUSAL_LM,
        )
        
        self.model = get_peft_model(self.model, lora_config)
        print(f"✅ LoRA adapter attached. Trainable parameters: {self.model.num_parameters()}")

    def load_dataset(self):
        """Loads and formats the cleaned medical JSON dataset"""
        print(f"📂 Loading dataset from: {self.dataset_path}")
        
        if not os.path.exists(self.dataset_path):
            print(f"❌ Dataset file not found at: {self.dataset_path}")
            sys.exit(1)
            
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        formatted_texts = []
        for item in data:
            instruction = item.get("instruction", "")
            output = item.get("output", "")
            
            if instruction and output:
                # Format to Phi-3 chat template
                text = f"<|user|>\n{instruction}<|end|>\n<|assistant|>\n{output}<|end|>"
                formatted_texts.append({"text": text})
                
        print(f"✅ Formatted {len(formatted_texts)} dialogue samples for training.")
        return formatted_texts

    def prepare_dataset(self, texts):
        """Tokenize the dataset"""
        print("🔧 Tokenizing dataset...")
        
        def tokenize_func(examples):
            tokenized = self.tokenizer(
                examples["text"],
                truncation=True,
                padding="max_length",
                max_length=512,
                return_tensors="pt"
            )
            tokenized["labels"] = tokenized["input_ids"].clone()
            return tokenized
            
        hf_dataset = Dataset.from_list(texts)
        tokenized_dataset = hf_dataset.map(
            tokenize_func,
            batched=True,
            remove_columns=["text"]
        )
        print("✅ Dataset tokenization completed.")
        return tokenized_dataset

    def run(self, output_dir="./medical_model_trained", epochs=3, batch_size=2):
        """Runs the full fine-tuning pipeline"""
        print("\n🚀 Starting Medical AI Assistant Fine-Tuning Pipeline")
        print("=" * 60)
        
        # 1. Setup model & LoRA
        self.setup_model()
        
        # 2. Load dataset
        texts = self.load_dataset()
        
        # 3. Tokenize dataset
        tokenized_ds = self.prepare_dataset(texts)
        
        # 4. Define training arguments
        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            gradient_accumulation_steps=4,
            learning_rate=2e-4,
            warmup_steps=50,
            logging_steps=10,
            save_strategy="epoch",
            remove_unused_columns=False,
            dataloader_drop_last=True,
            no_cuda=not torch.cuda.is_available(),
            fp16=torch.cuda.is_available(),
        )
        
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False
        )
        
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=tokenized_ds,
            data_collator=data_collator,
        )
        
        # 5. Train
        print("\n⏳ Training model...")
        trainer.train()
        
        # 6. Save model
        trainer.save_model()
        print(f"\n🎉 Fine-tuning completed successfully! Model saved to {output_dir}")

if __name__ == "__main__":
    # Allow custom dataset path as argument
    dataset = "../datasets/medical_dataset_clean.json"
    if len(sys.argv) > 1:
        dataset = sys.argv[1]
        
    trainer = MedicalModelTrainer(dataset_path=dataset)
    trainer.run()
