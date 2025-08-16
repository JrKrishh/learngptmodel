#!/usr/bin/env python3
"""
LearnGPT Lightweight - LoRA Adapter Testing
Tests the trained LoRA adapters with sample questions
"""

import os
import json
import torch
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel, PeftConfig
from config import config

class AdapterTester:
    def __init__(self):
        self.device = config.DEVICE
        self.base_model_name = config.BASE_MODEL
        self.tokenizer = None
        self.base_model = None
        self.current_adapter = None
        
    def load_base_model(self):
        """Load the base model and tokenizer"""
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
        
        # Load base model
        self.base_model = AutoModelForCausalLM.from_pretrained(
            self.base_model_name,
            quantization_config=bnb_config,
            device_map="auto",
            torch_dtype=torch.float16
        )
        
        print("✅ Base model loaded successfully")
    
    def load_adapter(self, adapter_name: str):
        """Load a specific LoRA adapter"""
        adapter_path = f"adapters/{adapter_name}.lora"
        
        if not os.path.exists(adapter_path):
            print(f"❌ Adapter not found: {adapter_path}")
            return False
        
        print(f"Loading adapter: {adapter_name}")
        
        # Load adapter configuration
        peft_config = PeftConfig.from_pretrained(adapter_path)
        
        # Load adapter
        self.current_adapter = PeftModel.from_pretrained(
            self.base_model, 
            adapter_path
        )
        
        print(f"✅ Adapter {adapter_name} loaded successfully")
        return True
    
    def generate_response(self, prompt: str, max_length: int = 512) -> str:
        """Generate response using the loaded adapter"""
        if self.current_adapter is None:
            print("❌ No adapter loaded")
            return "Error: No adapter loaded"
        
        # Tokenize input
        inputs = self.tokenizer(
            prompt, 
            return_tensors="pt", 
            truncation=True,
            max_length=config.MAX_SEQUENCE_LENGTH
        ).to(self.device)
        
        # Generate response
        with torch.no_grad():
            outputs = self.current_adapter.generate(
                **inputs,
                max_length=max_length,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
        
        # Decode response
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract only the generated part (after the prompt)
        response = response[len(prompt):].strip()
        
        return response
    
    def test_mathematics_adapter(self):
        """Test mathematics adapter with sample questions"""
        print("\n🧮 Testing Mathematics Adapter")
        
        if not self.load_adapter("mathematics_9"):
            return
        
        test_questions = [
            {
                "question": "Solve: x² - 5x + 6 = 0",
                "context": "Subject: Mathematics\nChapter: Algebra\nTopic: Quadratic Equations\nGrade: 9"
            },
            {
                "question": "Find the area of a triangle with base 6 cm and height 8 cm",
                "context": "Subject: Mathematics\nChapter: Geometry\nTopic: Area and Perimeter\nGrade: 9"
            },
            {
                "question": "Simplify: (x + 2)²",
                "context": "Subject: Mathematics\nChapter: Algebra\nTopic: Algebraic Identities\nGrade: 9"
            }
        ]
        
        for i, test in enumerate(test_questions, 1):
            print(f"\n--- Test {i} ---")
            print(f"Question: {test['question']}")
            
            prompt = f"""You are an expert CBSE tutor for Mathematics (Grade 9).

{test['context']}
Problem: {test['question']}

Provide a structured tutoring response with:
1. A probing question to guide the student's thinking
2. A helpful hint without giving away the answer
3. A step-by-step solution outline
4. A next learning suggestion

Response:"""
            
            response = self.generate_response(prompt)
            print(f"Response:\n{response}")
    
    def test_science_adapter(self):
        """Test science adapter with sample questions"""
        print("\n🔬 Testing Science Adapter")
        
        if not self.load_adapter("science_9"):
            return
        
        test_questions = [
            {
                "question": "What is Newton's second law of motion?",
                "context": "Subject: Science\nChapter: Physics\nTopic: Motion\nGrade: 9"
            },
            {
                "question": "Balance the equation: H₂ + O₂ → H₂O",
                "context": "Subject: Science\nChapter: Chemistry\nTopic: Chemical Reactions\nGrade: 9"
            },
            {
                "question": "What is the chemical formula for water?",
                "context": "Subject: Science\nChapter: Chemistry\nTopic: Chemical Formulas\nGrade: 9"
            }
        ]
        
        for i, test in enumerate(test_questions, 1):
            print(f"\n--- Test {i} ---")
            print(f"Question: {test['question']}")
            
            prompt = f"""You are an expert CBSE tutor for Science (Grade 9).

{test['context']}
Question: {test['question']}

Provide a structured tutoring response with:
1. A probing question to guide the student's thinking
2. A helpful hint without giving away the answer
3. A step-by-step solution outline
4. A next learning suggestion

Response:"""
            
            response = self.generate_response(prompt)
            print(f"Response:\n{response}")
    
    def test_all_adapters(self):
        """Test all available adapters"""
        print("🎯 Testing All Available Adapters")
        
        # Load base model
        self.load_base_model()
        
        # Check available adapters - only test the newly trained ones
        adapters_dir = Path("adapters")
        if not adapters_dir.exists():
            print("❌ No adapters directory found. Please train adapters first.")
            return
        
        # Only test the adapters we just trained
        trained_adapters = ["mathematics_9", "mathematics_10", "science_9", "science_10"]
        available_adapters = []
        
        for adapter in trained_adapters:
            adapter_path = adapters_dir / f"{adapter}.lora"
            if adapter_path.exists():
                available_adapters.append(adapter)
        
        if not available_adapters:
            print("❌ No trained adapters found. Please run training first.")
            return
        
        print(f"✅ Found {len(available_adapters)} trained adapters: {available_adapters}")
        
        # Test each adapter
        for adapter in available_adapters:
            print(f"\n{'='*50}")
            print(f"Testing Adapter: {adapter}")
            print(f"{'='*50}")
            
            if "mathematics" in adapter:
                self.test_mathematics_adapter()
            elif "science" in adapter:
                self.test_science_adapter()
            else:
                # Generic test for other subjects
                self.test_generic_adapter(adapter)
    
    def test_generic_adapter(self, adapter_name: str):
        """Test any adapter with a generic question"""
        if not self.load_adapter(adapter_name):
            return
        
        subject = adapter_name.split('_')[0].title()
        grade = adapter_name.split('_')[1]
        
        test_question = f"What are the key concepts in {subject} for Grade {grade}?"
        
        prompt = f"""You are an expert CBSE tutor for {subject} (Grade {grade}).

Subject: {subject}
Chapter: General Concepts
Topic: Introduction
Grade: {grade}

Question: {test_question}

Provide a structured tutoring response with:
1. A probing question to guide the student's thinking
2. A helpful hint without giving away the answer
3. A step-by-step solution outline
4. A next learning suggestion

Response:"""
        
        response = self.generate_response(prompt)
        print(f"Question: {test_question}")
        print(f"Response:\n{response}")
    
    def benchmark_performance(self):
        """Benchmark adapter performance"""
        print("\n📊 Benchmarking Adapter Performance")
        
        if self.current_adapter is None:
            print("❌ No adapter loaded for benchmarking")
            return
        
        import time
        
        test_prompt = """You are an expert CBSE tutor for Mathematics (Grade 9).

Subject: Mathematics
Chapter: Algebra
Topic: Linear Equations
Grade: 9

Problem: Solve: 2x + 3 = 11

Provide a structured tutoring response with:
1. A probing question to guide the student's thinking
2. A helpful hint without giving away the answer
3. A step-by-step solution outline
4. A next learning suggestion

Response:"""
        
        # Warm up
        print("Warming up...")
        for _ in range(3):
            self.generate_response(test_prompt, max_length=256)
        
        # Benchmark
        print("Running benchmark...")
        times = []
        for i in range(10):
            start_time = time.time()
            response = self.generate_response(test_prompt, max_length=256)
            end_time = time.time()
            times.append(end_time - start_time)
            print(f"Run {i+1}: {times[-1]:.2f}s")
        
        avg_time = sum(times) / len(times)
        print(f"\n📈 Performance Results:")
        print(f"Average response time: {avg_time:.2f}s")
        print(f"Fastest response: {min(times):.2f}s")
        print(f"Slowest response: {max(times):.2f}s")

def main():
    """Main testing function"""
    print("=" * 60)
    print("LearnGPT Lightweight - LoRA Adapter Testing")
    print("=" * 60)
    
    # Check CUDA availability
    if torch.cuda.is_available():
        print(f"✅ CUDA available: {torch.cuda.get_device_name()}")
        print(f"✅ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
    else:
        print("⚠️ CUDA not available, using CPU")
    
    # Initialize tester
    tester = AdapterTester()
    
    # Test all adapters
    tester.test_all_adapters()
    
    # Benchmark performance
    tester.benchmark_performance()
    
    print("\n🎉 Adapter testing completed!")

if __name__ == "__main__":
    main()
