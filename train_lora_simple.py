#!/usr/bin/env python3
"""
LearnGPT Lightweight - Simple LoRA Fine-tuning
Simplified training script optimized for GTX 1050 Ti
"""

import os
import json
import torch
import datetime
from pathlib import Path
from typing import Dict, List, Any
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    BitsAndBytesConfig,
    TrainingArguments,
    Trainer
)
from peft import (
    LoraConfig, 
    get_peft_model, 
    TaskType,
    prepare_model_for_kbit_training
)
from datasets import Dataset
from tqdm import tqdm
from config import config

class SimpleLoRATrainer:
    def __init__(self):
        self.device = config.DEVICE
        self.base_model_name = config.BASE_MODEL
        self.tokenizer = None
        self.model = None
        
        # Simplified LoRA configuration for GTX 1050 Ti
        self.lora_config = LoraConfig(
            r=8,  # Reduced rank for memory efficiency
            lora_alpha=16,
            target_modules=["q_proj", "v_proj"],
            lora_dropout=0.1,
            bias="none",
            task_type=TaskType.CAUSAL_LM
        )
        
        # Create directories
        self.setup_directories()
        
    def setup_directories(self):
        """Create necessary directories"""
        Path("adapters").mkdir(exist_ok=True)
        Path("checkpoints").mkdir(exist_ok=True)
        
    def load_base_model(self):
        """Load the base Qwen2.5-3B-Instruct model"""
        print(f"Loading base model: {self.base_model_name}")
        
        # 4-bit quantization config
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16
        )
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.base_model_name)
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model
        self.model = AutoModelForCausalLM.from_pretrained(
            self.base_model_name,
            quantization_config=bnb_config,
            device_map="auto",
            torch_dtype=torch.float16
        )
        
        # Prepare for LoRA training
        self.model = prepare_model_for_kbit_training(self.model)
        
        print("✅ Base model loaded successfully")
    
    def load_training_data(self) -> Dict[str, List[Dict]]:
        """Load training data from prepared JSON files"""
        print("Loading training data from prepared files...")
        
        training_data = {}
        training_dir = Path("training_data")
        
        if not training_dir.exists():
            print(f"❌ Training data directory not found: {training_dir}")
            return {}
        
        # Load individual subject files
        for json_file in training_dir.glob("*.json"):
            if json_file.name in ["training_summary.json", "all_subjects.json"]:
                continue
                
            subject_name = json_file.stem
            
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    subject_data = json.load(f)
                
                training_data[subject_name] = subject_data
                print(f"✅ Loaded {len(subject_data)} examples for {subject_name}")
                
            except Exception as e:
                print(f"❌ Failed to load {json_file}: {e}")
        
        print(f"✅ Loaded training data for {len(training_data)} subjects")
        return training_data
    
    def prepare_dataset(self, training_data: List[Dict]) -> Dataset:
        """Prepare dataset for training with proper tokenization"""
        print("Preparing dataset...")
        
        # Tokenize the data
        tokenized_data = []
        
        for example in tqdm(training_data, desc="Tokenizing"):
            # Combine prompt and response
            full_text = example["prompt"] + "\n\n" + example["response"]
            
            # Tokenize with proper padding
            tokenized = self.tokenizer(
                full_text,
                truncation=True,
                max_length=1024,  # Reduced for memory efficiency
                padding="max_length",
                return_tensors=None
            )
            
            tokenized_data.append({
                "input_ids": tokenized["input_ids"],
                "attention_mask": tokenized["attention_mask"],
                "labels": tokenized["input_ids"].copy()
            })
        
        # Create dataset
        dataset = Dataset.from_list(tokenized_data)
        print(f"✅ Dataset prepared with {len(dataset)} examples")
        
        return dataset
    
    def train_lora_adapter(self, subject_name: str, training_data: List[Dict]):
        """Train a LoRA adapter for a specific subject"""
        print(f"\n🚀 Training LoRA adapter for {subject_name}")
        
        # Prepare dataset
        dataset = self.prepare_dataset(training_data)
        
        # Split dataset
        train_size = int(0.8 * len(dataset))
        train_dataset = dataset.select(range(train_size))
        eval_dataset = dataset.select(range(train_size, len(dataset)))
        
        # Training arguments optimized for GTX 1050 Ti
        training_args = TrainingArguments(
            output_dir=f"checkpoints/{subject_name}",
            num_train_epochs=2,  # Reduced epochs
            per_device_train_batch_size=1,  # Single batch for memory
            per_device_eval_batch_size=1,
            gradient_accumulation_steps=8,  # Increased for effective batch size
            warmup_steps=50,
            learning_rate=1e-4,  # Reduced learning rate
            fp16=True,
            logging_steps=5,
            eval_strategy="no",  # Disable evaluation to save memory
            save_steps=100,
            save_total_limit=1,
            report_to=[],  # Disable wandb
            remove_unused_columns=False,
            dataloader_pin_memory=False,  # Disable for memory efficiency
        )
        
        # Create LoRA model
        lora_model = get_peft_model(self.model, self.lora_config)
        
        # Trainer
        trainer = Trainer(
            model=lora_model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=None,  # No evaluation dataset
        )
        
        # Train
        print(f"Starting training for {subject_name}...")
        trainer.train()
        
        # Save adapter
        adapter_path = f"adapters/{subject_name}.lora"
        trainer.save_model(adapter_path)
        
        # Save training info
        training_info = {
            "subject": subject_name,
            "base_model": self.base_model_name,
            "training_examples": len(training_data),
            "epochs": 2,
            "learning_rate": 1e-4,
            "lora_config": {
                "r": 8,
                "alpha": 16,
                "dropout": 0.1
            }
        }
        
        with open(f"{adapter_path}/training_info.json", "w") as f:
            json.dump(training_info, f, indent=2)
        
        print(f"✅ LoRA adapter saved to {adapter_path}")
        
        return adapter_path
    
    def train_all_subjects(self):
        """Train LoRA adapters for all subjects"""
        print("🎯 Starting LoRA training for all subjects")
        
        # Load base model
        self.load_base_model()
        
        # Load training data
        training_data = self.load_training_data()
        
        if not training_data:
            print("❌ No training data found. Please run prepare_training_data.py first.")
            return
        
        # Train adapters for each subject
        trained_adapters = {}
        
        for subject_key, subject_data in training_data.items():
            if len(subject_data) < 5:  # Reduced minimum requirement
                print(f"⚠️ Skipping {subject_key} - insufficient data ({len(subject_data)} examples)")
                continue
                
            try:
                adapter_path = self.train_lora_adapter(subject_key, subject_data)
                trained_adapters[subject_key] = adapter_path
            except Exception as e:
                print(f"❌ Failed to train {subject_key}: {e}")
        
        # Save training summary
        summary = {
            "total_subjects": len(training_data),
            "trained_adapters": len(trained_adapters),
            "adapters": trained_adapters,
            "base_model": self.base_model_name,
            "training_date": str(datetime.datetime.now())
        }
        
        with open("training_summary.json", "w") as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n🎉 Training completed!")
        print(f"✅ Trained {len(trained_adapters)} LoRA adapters")
        print(f"📁 Adapters saved in: adapters/")
        print(f"📊 Summary saved as: training_summary.json")

def main():
    """Main training function"""
    print("=" * 60)
    print("LearnGPT Lightweight - Simple LoRA Fine-tuning")
    print("=" * 60)
    
    # Check CUDA availability
    if torch.cuda.is_available():
        print(f"✅ CUDA available: {torch.cuda.get_device_name()}")
        print(f"✅ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
    else:
        print("⚠️ CUDA not available, using CPU")
    
    # Initialize trainer
    trainer = SimpleLoRATrainer()
    
    # Train all subjects
    trainer.train_all_subjects()

if __name__ == "__main__":
    main()
