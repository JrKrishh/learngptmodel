"""
Lightweight Tutor LLM with LoRA Adapters
Generates structured responses: probe → hint → solution-outline
Optimized for GTX 1050 Ti with 4-bit quantization
"""

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel, LoraConfig, get_peft_model
from typing import Dict, List, Optional, Any
import json
import re
from config import config
import os

class TutorLLM:
    def __init__(self):
        self.device = config.DEVICE
        self.tokenizer = None
        self.base_model = None
        self.current_adapter = None
        self.subject_adapters = {}
        
        self._load_base_model()
        self._load_adapters()
    
    def _load_base_model(self):
        """Load the base model with 4-bit quantization"""
        try:
            # Use Qwen2.5-3B-Instruct for better tutoring performance
            model_name = config.BASE_MODEL  # "Qwen/Qwen2.5-3B-Instruct"
            
            # 4-bit quantization config
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_use_double_quant=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16
            )
            
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.tokenizer.pad_token = self.tokenizer.eos_token
            
            self.base_model = AutoModelForCausalLM.from_pretrained(
                model_name,
                quantization_config=bnb_config,
                device_map="auto",
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            )
            
            print(f"Loaded base model: {model_name}")
            
        except Exception as e:
            print(f"Warning: Could not load base model: {e}")
            self.base_model = None
    
    def _load_adapters(self):
        """Load subject-specific LoRA adapters"""
        if not self.base_model:
            return
        
        try:
            # LoRA configuration
            lora_config = LoraConfig(
                r=config.LORA_R,
                lora_alpha=config.LORA_ALPHA,
                target_modules=["q_proj", "v_proj"],
                lora_dropout=config.LORA_DROPOUT,
                bias="none",
                task_type="CAUSAL_LM"
            )
            
            # Load adapters for each subject
            for subject, adapter_path in config.SUBJECT_ADAPTERS.items():
                try:
                    if os.path.exists(adapter_path):
                        adapter_model = PeftModel.from_pretrained(
                            self.base_model,
                            adapter_path,
                            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
                        )
                        self.subject_adapters[subject] = adapter_model
                        print(f"Loaded adapter for {subject}")
                    else:
                        print(f"Adapter not found for {subject}: {adapter_path}")
                except Exception as e:
                    print(f"Could not load adapter for {subject}: {e}")
            
        except Exception as e:
            print(f"Warning: Could not load adapters: {e}")
    
    def switch_adapter(self, subject: str):
        """Switch to subject-specific adapter"""
        if subject in self.subject_adapters:
            self.current_adapter = self.subject_adapters[subject]
            print(f"Switched to {subject} adapter")
        else:
            self.current_adapter = self.base_model
            print(f"No adapter for {subject}, using base model")
    
    def generate_response(self, question: str, context: List[Dict], mode: str = "practice") -> Dict:
        """
        Generate structured tutoring response
        
        Args:
            question: Student's question
            context: Retrieved RAG context
            mode: "practice", "explain", or "exam"
            
        Returns:
            Structured response with probe, hint, outline, and metadata
        """
        if not self.base_model:
            return self._fallback_response(question, context, mode)
        
        try:
            # Prepare prompt
            prompt = self._build_prompt(question, context, mode)
            
            # Generate response
            model = self.current_adapter or self.base_model
            
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=config.MAX_SEQUENCE_LENGTH,
                padding=True
            )
            
            if self.device == "cuda":
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_new_tokens=256,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            response_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Parse structured response
            structured_response = self._parse_response(response_text, question, context)
            
            return structured_response
            
        except Exception as e:
            print(f"Error generating response: {e}")
            return self._fallback_response(question, context, mode)
    
    def _build_prompt(self, question: str, context: List[Dict], mode: str) -> str:
        """Build prompt for the model"""
        
        # Context text
        context_text = "\n".join([item["text"] for item in context[:3]])
        
        # Mode-specific instructions
        mode_instructions = {
            "practice": "Provide a probing question, helpful hint, and solution outline.",
            "explain": "Provide a clear explanation with examples and key concepts.",
            "exam": "Provide a concise solution with key steps and final answer."
        }
        
        prompt = f"""Context: {context_text}

Question: {question}
Mode: {mode}

Instructions: {mode_instructions.get(mode, mode_instructions['practice'])}

Generate a structured response in the following format:
{{
    "mode": "{mode}",
    "blocks": [
        {{"type": "probe", "text": "..."}},
        {{"type": "hint", "text": "..."}},
        {{"type": "outline", "text": "..."}}
    ],
    "citations": [{{"title": "...", "loc": "..."}}],
    "tags": ["..."],
    "next_suggestion": {{"skill": "...", "type": "..."}}
}}

Response:"""
        
        return prompt
    
    def _parse_response(self, response_text: str, question: str, context: List[Dict]) -> Dict:
        """Parse the model response into structured format"""
        
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group())
                return parsed
        except:
            pass
        
        # Fallback parsing
        return self._fallback_parsing(response_text, question, context)
    
    def _fallback_parsing(self, response_text: str, question: str, context: List[Dict]) -> Dict:
        """Fallback parsing when JSON extraction fails"""
        
        # Extract citations from context
        citations = []
        for item in context:
            metadata = item.get("metadata", {})
            citations.append({
                "title": metadata.get("title", "CBSE Content"),
                "loc": metadata.get("location", "Unknown location")
            })
        
        # Simple text parsing
        blocks = []
        
        # Look for probe questions
        probe_match = re.search(r'probe[:\s]*(.+)', response_text, re.IGNORECASE)
        if probe_match:
            blocks.append({
                "type": "probe",
                "text": probe_match.group(1).strip()
            })
        
        # Look for hints
        hint_match = re.search(r'hint[:\s]*(.+)', response_text, re.IGNORECASE)
        if hint_match:
            blocks.append({
                "type": "hint",
                "text": hint_match.group(1).strip()
            })
        
        # Look for solution outline
        outline_match = re.search(r'outline[:\s]*(.+)', response_text, re.IGNORECASE)
        if outline_match:
            blocks.append({
                "type": "outline",
                "text": outline_match.group(1).strip()
            })
        
        # If no structured blocks found, create from response text
        if not blocks:
            lines = response_text.split('\n')
            if len(lines) >= 3:
                blocks = [
                    {"type": "probe", "text": lines[0]},
                    {"type": "hint", "text": lines[1]},
                    {"type": "outline", "text": lines[2]}
                ]
            else:
                blocks = [{"type": "explanation", "text": response_text}]
        
        return {
            "mode": "practice",
            "blocks": blocks,
            "citations": citations,
            "tags": [],
            "next_suggestion": {"skill": "general", "type": "practice"}
        }
    
    def _fallback_response(self, question: str, context: List[Dict], mode: str) -> Dict:
        """Fallback response when model is not available"""
        
        # Simple rule-based response
        context_text = " ".join([item["text"] for item in context[:2]])
        
        if "equation" in question.lower() or "solve" in question.lower():
            probe = "What type of equation is this? Can you identify the variables?"
            hint = "Look for the standard form and identify coefficients."
            outline = "1. Identify equation type\n2. Apply appropriate method\n3. Solve step by step"
        elif "calculate" in question.lower():
            probe = "What formula should you use? What are the given values?"
            hint = "Check the units and make sure they match the formula."
            outline = "1. Identify formula\n2. Substitute values\n3. Calculate result"
        else:
            probe = "What is the main concept being tested here?"
            hint = "Review the key definitions and principles."
            outline = "1. Understand the concept\n2. Apply relevant principles\n3. Draw conclusion"
        
        citations = []
        for item in context:
            metadata = item.get("metadata", {})
            citations.append({
                "title": metadata.get("title", "CBSE Content"),
                "loc": metadata.get("location", "Unknown location")
            })
        
        return {
            "mode": mode,
            "blocks": [
                {"type": "probe", "text": probe},
                {"type": "hint", "text": hint},
                {"type": "outline", "text": outline}
            ],
            "citations": citations,
            "tags": [],
            "next_suggestion": {"skill": "general", "type": "practice"}
        }
    
    def batch_generate(self, questions: List[str], contexts: List[List[Dict]], 
                      subjects: List[str], mode: str = "practice") -> List[Dict]:
        """Generate responses for multiple questions efficiently"""
        
        results = []
        
        for i, (question, context, subject) in enumerate(zip(questions, contexts, subjects)):
            # Switch adapter for each subject
            self.switch_adapter(subject)
            
            # Generate response
            response = self.generate_response(question, context, mode)
            results.append(response)
        
        return results

# Global tutor instance
tutor_llm = TutorLLM()
