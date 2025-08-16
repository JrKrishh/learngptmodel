"""
Lightweight Router for Question Classification
Detects subject, chapter, skills, and difficulty from student questions
"""

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from typing import Dict, List, Tuple
import numpy as np
from config import config

class QuestionRouter:
    def __init__(self):
        self.device = config.DEVICE
        self.tokenizer = None
        self.model = None
        self.skill_classifier = None
        self.difficulty_classifier = None
        
        # Subject keywords for rule-based fallback
        self.subject_keywords = {
            "math": ["equation", "solve", "calculate", "formula", "algebra", "geometry", "trigonometry", "statistics"],
            "physics": ["force", "motion", "energy", "light", "electricity", "magnetism", "wave", "velocity"],
            "chemistry": ["reaction", "molecule", "atom", "bond", "acid", "base", "element", "compound"],
            "biology": ["cell", "organism", "tissue", "organ", "system", "process", "function", "structure"]
        }
        
        self._load_models()
    
    def _load_models(self):
        """Load lightweight classification models"""
        try:
            # Load Phi-3.5-mini for subject classification
            model_name = config.ROUTER_MODEL  # "microsoft/Phi-3.5-mini"
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(
                model_name, 
                num_labels=4,  # 4 subjects
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32
            )
            
            if self.device == "cuda":
                self.model = self.model.to(self.device)
                self.model = self.model.half()  # Use half precision
            
        except Exception as e:
            print(f"Warning: Could not load ML models, using rule-based classification: {e}")
            self.model = None
    
    def classify_question(self, question: str) -> Dict:
        """
        Classify a question to determine subject, chapter, skills, and difficulty
        
        Returns:
            {
                "subject": str,
                "chapter": str, 
                "skills": List[str],
                "difficulty": int (1-5),
                "confidence": float
            }
        """
        # Clean and preprocess question
        question_clean = self._preprocess_question(question)
        
        # Classify subject
        subject, subject_conf = self._classify_subject(question_clean)
        
        # Determine chapter and skills
        chapter, skills = self._extract_chapter_skills(question_clean, subject)
        
        # Estimate difficulty
        difficulty = self._estimate_difficulty(question_clean, subject, skills)
        
        return {
            "subject": subject,
            "chapter": chapter,
            "skills": skills,
            "difficulty": difficulty,
            "confidence": subject_conf
        }
    
    def _preprocess_question(self, question: str) -> str:
        """Clean and normalize question text"""
        import re
        
        # Remove extra whitespace
        question = re.sub(r'\s+', ' ', question.strip())
        
        # Convert to lowercase for keyword matching
        question_lower = question.lower()
        
        return question_lower
    
    def _classify_subject(self, question: str) -> Tuple[str, float]:
        """Classify the subject using ML model or rule-based approach"""
        
        if self.model is not None:
            try:
                # Use ML model
                inputs = self.tokenizer(
                    question, 
                    return_tensors="pt", 
                    truncation=True, 
                    max_length=128,
                    padding=True
                )
                
                if self.device == "cuda":
                    inputs = {k: v.to(self.device) for k, v in inputs.items()}
                
                with torch.no_grad():
                    outputs = self.model(**inputs)
                    probabilities = torch.softmax(outputs.logits, dim=1)
                    predicted_class = torch.argmax(probabilities, dim=1).item()
                    confidence = probabilities[0][predicted_class].item()
                
                subjects = ["math", "physics", "chemistry", "biology"]
                return subjects[predicted_class], confidence
                
            except Exception as e:
                print(f"ML classification failed, using rule-based: {e}")
        
        # Rule-based classification
        return self._rule_based_subject_classification(question)
    
    def _rule_based_subject_classification(self, question: str) -> Tuple[str, float]:
        """Rule-based subject classification using keyword matching"""
        scores = {}
        
        for subject, keywords in self.subject_keywords.items():
            score = sum(1 for keyword in keywords if keyword in question)
            scores[subject] = score
        
        if not any(scores.values()):
            # Default to math if no keywords found
            return "math", 0.5
        
        # Find subject with highest score
        best_subject = max(scores, key=scores.get)
        max_score = scores[best_subject]
        total_keywords = len(self.subject_keywords[best_subject])
        confidence = min(max_score / total_keywords, 1.0)
        
        return best_subject, confidence
    
    def _extract_chapter_skills(self, question: str, subject: str) -> Tuple[str, List[str]]:
        """Extract chapter and skills based on subject and question content"""
        
        skill_graph = config.SKILL_GRAPH.get(subject, {})
        
        # Simple keyword-based chapter detection
        chapter_keywords = {
            "math": {
                "algebra": ["equation", "solve", "quadratic", "linear", "polynomial"],
                "geometry": ["triangle", "circle", "area", "perimeter", "angle"],
                "trigonometry": ["sine", "cosine", "tangent", "angle", "ratio"],
                "statistics": ["mean", "median", "probability", "data", "graph"]
            },
            "physics": {
                "mechanics": ["force", "motion", "velocity", "acceleration", "energy"],
                "optics": ["light", "lens", "mirror", "reflection", "refraction"],
                "electricity": ["current", "voltage", "circuit", "resistance", "power"]
            },
            "chemistry": {
                "reactions": ["reaction", "balance", "equation", "product", "reactant"],
                "atoms": ["atom", "molecule", "bond", "structure", "element"]
            },
            "biology": {
                "cells": ["cell", "nucleus", "membrane", "organelle", "division"],
                "life_processes": ["nutrition", "respiration", "transport", "excretion"]
            }
        }
        
        subject_chapters = chapter_keywords.get(subject, {})
        chapter_scores = {}
        
        for chapter, keywords in subject_chapters.items():
            score = sum(1 for keyword in keywords if keyword in question)
            chapter_scores[chapter] = score
        
        if not any(chapter_scores.values()):
            # Default to first chapter
            default_chapter = list(skill_graph.keys())[0] if skill_graph else "general"
        else:
            default_chapter = max(chapter_scores, key=chapter_scores.get)
        
        # Get skills for the detected chapter
        skills = skill_graph.get(default_chapter, [])
        
        return default_chapter, skills
    
    def _estimate_difficulty(self, question: str, subject: str, skills: List[str]) -> int:
        """Estimate question difficulty (1-5 scale)"""
        
        # Simple heuristics for difficulty estimation
        difficulty_indicators = {
            "length": len(question.split()),
            "complex_terms": len([word for word in question.split() if len(word) > 8]),
            "numbers": len([word for word in question.split() if word.replace('.', '').replace('-', '').isdigit()]),
            "formulas": question.count('=') + question.count('+') + question.count('-') + question.count('*') + question.count('/')
        }
        
        # Calculate difficulty score
        score = 0
        score += min(difficulty_indicators["length"] / 20, 1) * 2  # Length factor
        score += min(difficulty_indicators["complex_terms"] / 5, 1) * 1.5  # Complexity factor
        score += min(difficulty_indicators["numbers"] / 3, 1) * 1  # Numerical factor
        score += min(difficulty_indicators["formulas"] / 2, 1) * 1.5  # Formula factor
        
        # Map to 1-5 scale
        difficulty = max(1, min(5, int(score + 1)))
        
        return difficulty
    
    def batch_classify(self, questions: List[str]) -> List[Dict]:
        """Classify multiple questions efficiently"""
        results = []
        
        for question in questions:
            result = self.classify_question(question)
            results.append(result)
        
        return results

# Global router instance
router = QuestionRouter()
