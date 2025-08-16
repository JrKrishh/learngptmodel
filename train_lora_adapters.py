#!/usr/bin/env python3
"""
LearnGPT Lightweight - LoRA Fine-tuning Pipeline
Fine-tunes Qwen2.5-3B-Instruct model with subject-specific LoRA adapters
"""

import os
import json
import torch
import sqlite3
import datetime
from pathlib import Path
from typing import Dict, List, Any
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    BitsAndBytesConfig,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from peft import (
    LoraConfig, 
    get_peft_model, 
    TaskType,
    prepare_model_for_kbit_training
)
from datasets import Dataset
import numpy as np
from tqdm import tqdm
from config import config

class LoRATrainer:
    def __init__(self):
        self.device = config.DEVICE
        self.base_model_name = config.BASE_MODEL
        self.tokenizer = None
        self.model = None
        
        # Training configuration
        self.lora_config = LoraConfig(
            r=config.LORA_R,
            lora_alpha=config.LORA_ALPHA,
            target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
            lora_dropout=config.LORA_DROPOUT,
            bias="none",
            task_type=TaskType.CAUSAL_LM
        )
        
        # Create directories
        self.setup_directories()
        
    def setup_directories(self):
        """Create necessary directories"""
        Path("adapters").mkdir(exist_ok=True)
        Path("training_data").mkdir(exist_ok=True)
        Path("logs").mkdir(exist_ok=True)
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
        
    def extract_training_data_from_db(self) -> Dict[str, List[Dict]]:
        """Extract training data from the existing database"""
        print("Extracting training data from database...")
        
        # Connect to the main LearnGPT database
        db_path = "../learngpt.db"  # Adjust path as needed
        if not os.path.exists(db_path):
            print(f"❌ Database not found at {db_path}")
            return {}
            
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all subjects
        cursor.execute("SELECT id, name, grade FROM subject")
        subjects = cursor.fetchall()
        
        training_data = {}
        
        for subject_id, subject_name, grade in subjects:
            print(f"Processing {subject_name} (Grade {grade})...")
            
            # Get chapters for this subject
            cursor.execute("""
                SELECT id, name FROM chapter 
                WHERE subject_id = ?
            """, (subject_id,))
            chapters = cursor.fetchall()
            
            subject_data = []
            
            for chapter_id, chapter_name in chapters:
                # Get topics
                cursor.execute("""
                    SELECT id, name, content FROM topic 
                    WHERE chapter_id = ?
                """, (chapter_id,))
                topics = cursor.fetchall()
                
                for topic_id, topic_name, topic_content in topics:
                    # Get examples
                    cursor.execute("""
                        SELECT problem, solution, explanation, difficulty 
                        FROM example 
                        WHERE topic_id = ?
                    """, (topic_id,))
                    examples = cursor.fetchall()
                    
                    # Get questions
                    cursor.execute("""
                        SELECT question_text, rubric, difficulty 
                        FROM question 
                        WHERE topic_id = ?
                    """, (topic_id,))
                    questions = cursor.fetchall()
                    
                    # Create training examples
                    for problem, solution, explanation, difficulty in examples:
                        training_example = self.create_training_example(
                            subject_name, chapter_name, topic_name,
                            problem, solution, explanation, difficulty,
                            "example"
                        )
                        subject_data.append(training_example)
                    
                    for question_text, rubric, difficulty in questions:
                        training_example = self.create_training_example(
                            subject_name, chapter_name, topic_name,
                            question_text, "", "", difficulty,
                            "question"
                        )
                        subject_data.append(training_example)
            
            training_data[f"{subject_name.lower()}_{grade}"] = subject_data
            
        conn.close()
        print(f"✅ Extracted training data for {len(training_data)} subjects")
        return training_data
    
    def load_training_data_from_files(self) -> Dict[str, List[Dict]]:
        """Load training data from prepared JSON files"""
        print("Loading training data from prepared files...")
        
        training_data = {}
        training_dir = Path("training_data")
        
        if not training_dir.exists():
            print(f"❌ Training data directory not found: {training_dir}")
            return {}
        
        # Load individual subject files
        for json_file in training_dir.glob("*.json"):
            if json_file.name == "training_summary.json" or json_file.name == "all_subjects.json":
                continue
                
            subject_name = json_file.stem  # Remove .json extension
            
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    subject_data = json.load(f)
                
                training_data[subject_name] = subject_data
                print(f"✅ Loaded {len(subject_data)} examples for {subject_name}")
                
            except Exception as e:
                print(f"❌ Failed to load {json_file}: {e}")
        
        print(f"✅ Loaded training data for {len(training_data)} subjects")
        return training_data
    
    def create_training_example(self, subject, chapter, topic, problem, solution, 
                               explanation, difficulty, example_type) -> Dict:
        """Create a structured training example"""
        
        # Create context
        context = f"Subject: {subject}\nChapter: {chapter}\nTopic: {topic}\n"
        
        if example_type == "example":
            prompt = f"""You are an expert tutor for CBSE {subject}. 

{context}
Problem: {problem}

Provide a structured response with:
1. A probing question to guide the student
2. A helpful hint
3. A step-by-step solution outline

Response:"""
            
            response = f"""Let me help you with this {subject.lower()} problem.

**Probing Question:** What type of {topic.lower()} problem is this? Can you identify the key concepts involved?

**Hint:** {explanation}

**Solution Outline:**
1. {solution.split('.')[0] if solution else 'Apply the relevant formula or method'}
2. {' '.join(solution.split('.')[1:]) if solution and '.' in solution else 'Solve step by step'}
3. Verify your answer

**Next Suggestion:** Practice similar {topic.lower()} problems to strengthen your understanding."""
            
        else:  # question
            prompt = f"""You are an expert tutor for CBSE {subject}.

{context}
Question: {problem}

Provide a structured response with:
1. A probing question to guide the student
2. A helpful hint
3. A step-by-step solution outline

Response:"""
            
            response = f"""Let me help you with this {subject.lower()} question.

**Probing Question:** What is the main concept being tested here? Can you identify the key elements?

**Hint:** Review the {topic.lower()} concepts and apply the relevant principles.

**Solution Outline:**
1. Understand what the question is asking
2. Apply the appropriate {topic.lower()} method
3. Solve systematically
4. Check your answer

**Next Suggestion:** Practice more {topic.lower()} questions to improve your skills."""
        
        return {
            "prompt": prompt,
            "response": response,
            "subject": subject,
            "chapter": chapter,
            "topic": topic,
            "difficulty": difficulty,
            "type": example_type
        }
    
    def prepare_dataset(self, training_data: List[Dict]) -> Dataset:
        """Prepare dataset for training"""
        print("Preparing dataset...")
        
        # Tokenize the data
        tokenized_data = []
        
        for example in tqdm(training_data, desc="Tokenizing"):
            # Combine prompt and response
            full_text = example["prompt"] + "\n\n" + example["response"]
            
            # Tokenize
            tokenized = self.tokenizer(
                full_text,
                truncation=True,
                max_length=config.MAX_SEQUENCE_LENGTH,
                padding=False,
                return_tensors=None
            )
            
            # Ensure labels are properly formatted
            labels = tokenized["input_ids"].copy()
            
            tokenized_data.append({
                "input_ids": tokenized["input_ids"],
                "attention_mask": tokenized["attention_mask"],
                "labels": labels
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
        
        # Data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False
        )
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=f"checkpoints/{subject_name}",
            num_train_epochs=3,
            per_device_train_batch_size=2,
            per_device_eval_batch_size=2,
            gradient_accumulation_steps=4,
            warmup_steps=100,
            learning_rate=2e-4,
            fp16=True,
            logging_steps=10,
            eval_strategy="steps",
            eval_steps=100,
            save_steps=200,
            save_total_limit=2,
            load_best_model_at_end=True,
            metric_for_best_model="eval_loss",
            greater_is_better=False,
            report_to=[],  # Disable wandb
            remove_unused_columns=False,
        )
        
        # Create LoRA model
        lora_model = get_peft_model(self.model, self.lora_config)
        
        # Trainer
        trainer = Trainer(
            model=lora_model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=eval_dataset,
            data_collator=data_collator,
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
            "epochs": 3,
            "learning_rate": 2e-4,
            "lora_config": {
                "r": config.LORA_R,
                "alpha": config.LORA_ALPHA,
                "dropout": config.LORA_DROPOUT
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
        
        # Load training data from prepared files
        training_data = self.load_training_data_from_files()
        
        if not training_data:
            print("❌ No training data found. Please run prepare_training_data.py first.")
            return
        
        # Train adapters for each subject
        trained_adapters = {}
        
        for subject_key, subject_data in training_data.items():
            if len(subject_data) < 10:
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
    print("LearnGPT Lightweight - LoRA Fine-tuning Pipeline")
    print("=" * 60)
    
    # Check CUDA availability
    if torch.cuda.is_available():
        print(f"✅ CUDA available: {torch.cuda.get_device_name()}")
        print(f"✅ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
    else:
        print("⚠️ CUDA not available, using CPU (training will be slow)")
    
    # Initialize trainer
    trainer = LoRATrainer()
    
    # Train all subjects
    trainer.train_all_subjects()

if __name__ == "__main__":
    main()
