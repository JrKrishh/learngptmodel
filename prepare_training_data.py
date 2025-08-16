#!/usr/bin/env python3
"""
LearnGPT Lightweight - Training Data Preparation
Prepares comprehensive training data for LoRA fine-tuning
"""

import os
import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Any
import random

class TrainingDataPreparator:
    def __init__(self):
        self.training_data_dir = Path("training_data")
        self.training_data_dir.mkdir(exist_ok=True)
        
    def extract_from_database(self) -> Dict[str, List[Dict]]:
        """Extract training data from the main LearnGPT database"""
        print("📊 Extracting data from database...")
        
        # Try different possible database paths
        db_paths = [
            "../learngpt.db",
            "../data/learngpt.db", 
            "learngpt.db",
            "data/learngpt.db"
        ]
        
        db_path = None
        for path in db_paths:
            if os.path.exists(path):
                db_path = path
                break
        
        if not db_path:
            print("❌ Database not found. Creating sample training data...")
            return self.create_sample_data()
        
        print(f"✅ Found database at: {db_path}")
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all subjects
        cursor.execute("SELECT id, name, grade FROM subject")
        subjects = cursor.fetchall()
        
        training_data = {}
        
        for subject_id, subject_name, grade in subjects:
            print(f"Processing {subject_name} (Grade {grade})...")
            
            # Get chapters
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
                            "example", grade
                        )
                        subject_data.append(training_example)
                    
                    for question_text, rubric, difficulty in questions:
                        training_example = self.create_training_example(
                            subject_name, chapter_name, topic_name,
                            question_text, "", "", difficulty,
                            "question", grade
                        )
                        subject_data.append(training_example)
            
            training_data[f"{subject_name.lower()}_{grade}"] = subject_data
        
        conn.close()
        print(f"✅ Extracted {sum(len(data) for data in training_data.values())} training examples")
        return training_data
    
    def create_sample_data(self) -> Dict[str, List[Dict]]:
        """Create sample training data for testing"""
        print("📝 Creating sample training data...")
        
        sample_data = {
            "mathematics_9": self.create_math_samples("9"),
            "mathematics_10": self.create_math_samples("10"),
            "science_9": self.create_science_samples("9"),
            "science_10": self.create_science_samples("10")
        }
        
        return sample_data
    
    def create_math_samples(self, grade: str) -> List[Dict]:
        """Create sample mathematics training data"""
        samples = []
        
        # Algebra examples
        algebra_problems = [
            ("Solve: x² - 5x + 6 = 0", "x² - 5x + 6 = (x - 2)(x - 3) = 0, so x = 2 or x = 3", "Factorize the quadratic equation"),
            ("Find the value of x: 2x + 3 = 11", "2x + 3 = 11 → 2x = 8 → x = 4", "Isolate the variable x"),
            ("Simplify: (x + 2)²", "(x + 2)² = x² + 4x + 4", "Use the formula (a + b)² = a² + 2ab + b²")
        ]
        
        for problem, solution, explanation in algebra_problems:
            sample = self.create_training_example(
                "Mathematics", "Algebra", "Linear Equations",
                problem, solution, explanation, "medium",
                "example", grade
            )
            samples.append(sample)
        
        # Geometry examples
        geometry_problems = [
            ("Find the area of a triangle with base 6 cm and height 8 cm", "Area = ½ × base × height = ½ × 6 × 8 = 24 cm²", "Use the area formula for triangles"),
            ("Calculate the perimeter of a rectangle with length 10 cm and width 5 cm", "Perimeter = 2(l + w) = 2(10 + 5) = 30 cm", "Use the perimeter formula for rectangles")
        ]
        
        for problem, solution, explanation in geometry_problems:
            sample = self.create_training_example(
                "Mathematics", "Geometry", "Area and Perimeter",
                problem, solution, explanation, "easy",
                "example", grade
            )
            samples.append(sample)
        
        return samples
    
    def create_science_samples(self, grade: str) -> List[Dict]:
        """Create sample science training data"""
        samples = []
        
        # Physics examples
        physics_problems = [
            ("What is Newton's second law of motion?", "F = ma, where F is force, m is mass, and a is acceleration", "The law relates force, mass, and acceleration"),
            ("Calculate the speed of an object that travels 100 meters in 20 seconds", "Speed = distance/time = 100/20 = 5 m/s", "Use the formula speed = distance/time")
        ]
        
        for problem, solution, explanation in physics_problems:
            sample = self.create_training_example(
                "Science", "Physics", "Motion",
                problem, solution, explanation, "medium",
                "example", grade
            )
            samples.append(sample)
        
        # Chemistry examples
        chemistry_problems = [
            ("Balance the equation: H₂ + O₂ → H₂O", "2H₂ + O₂ → 2H₂O", "Ensure equal number of atoms on both sides"),
            ("What is the chemical formula for water?", "H₂O", "Water consists of two hydrogen atoms and one oxygen atom")
        ]
        
        for problem, solution, explanation in chemistry_problems:
            sample = self.create_training_example(
                "Science", "Chemistry", "Chemical Reactions",
                problem, solution, explanation, "easy",
                "example", grade
            )
            samples.append(sample)
        
        return samples
    
    def create_training_example(self, subject, chapter, topic, problem, solution, 
                               explanation, difficulty, example_type, grade) -> Dict:
        """Create a structured training example"""
        
        # Create context
        context = f"Subject: {subject}\nChapter: {chapter}\nTopic: {topic}\nGrade: {grade}\n"
        
        if example_type == "example":
            prompt = f"""You are an expert CBSE tutor for {subject} (Grade {grade}). 

{context}
Problem: {problem}

Provide a structured tutoring response with:
1. A probing question to guide the student's thinking
2. A helpful hint without giving away the answer
3. A step-by-step solution outline
4. A next learning suggestion

Response:"""
            
            response = f"""Let me help you with this {subject.lower()} problem.

**Probing Question:** What type of {topic.lower()} problem is this? Can you identify the key concepts and formulas that might be relevant?

**Hint:** {explanation}

**Solution Outline:**
1. {solution.split('.')[0] if solution else 'Identify the given information and what needs to be found'}
2. {' '.join(solution.split('.')[1:]) if solution and '.' in solution else 'Apply the appropriate method or formula'}
3. {'Verify your answer and check if it makes sense' if solution else 'Solve step by step'}

**Next Suggestion:** Practice similar {topic.lower()} problems to strengthen your understanding. Try varying the numbers to see how the solution changes."""
            
        else:  # question
            prompt = f"""You are an expert CBSE tutor for {subject} (Grade {grade}).

{context}
Question: {problem}

Provide a structured tutoring response with:
1. A probing question to guide the student's thinking
2. A helpful hint without giving away the answer
3. A step-by-step solution outline
4. A next learning suggestion

Response:"""
            
            response = f"""Let me help you with this {subject.lower()} question.

**Probing Question:** What is the main concept being tested here? Can you identify the key elements and what the question is asking you to find?

**Hint:** Review the {topic.lower()} concepts and think about which principles or formulas apply to this situation.

**Solution Outline:**
1. Understand what the question is asking for
2. Identify the relevant {topic.lower()} concepts
3. Apply the appropriate method or formula
4. Solve systematically step by step
5. Check your answer for reasonableness

**Next Suggestion:** Practice more {topic.lower()} questions to improve your problem-solving skills. Try to identify patterns in similar questions."""
        
        return {
            "prompt": prompt,
            "response": response,
            "subject": subject,
            "chapter": chapter,
            "topic": topic,
            "difficulty": difficulty,
            "type": example_type,
            "grade": grade
        }
    
    def augment_data(self, training_data: Dict[str, List[Dict]]) -> Dict[str, List[Dict]]:
        """Augment training data with variations"""
        print("🔄 Augmenting training data...")
        
        augmented_data = {}
        
        for subject_key, subject_data in training_data.items():
            augmented_subject_data = subject_data.copy()
            
            # Create variations of existing examples
            for example in subject_data:
                # Create difficulty variations
                difficulties = ["easy", "medium", "hard"]
                for diff in difficulties:
                    if diff != example["difficulty"]:
                        variation = example.copy()
                        variation["difficulty"] = diff
                        variation["prompt"] = variation["prompt"].replace(
                            f"Grade {example['grade']}", 
                            f"Grade {example['grade']} ({diff} level)"
                        )
                        augmented_subject_data.append(variation)
                
                # Create topic variations
                topics = ["Basic Concepts", "Advanced Applications", "Problem Solving"]
                for topic in topics:
                    if topic != example["topic"]:
                        variation = example.copy()
                        variation["topic"] = topic
                        variation["prompt"] = variation["prompt"].replace(
                            f"Topic: {example['topic']}", 
                            f"Topic: {topic}"
                        )
                        augmented_subject_data.append(variation)
            
            augmented_data[subject_key] = augmented_subject_data
        
        print(f"✅ Augmented data: {sum(len(data) for data in augmented_data.values())} total examples")
        return augmented_data
    
    def save_training_data(self, training_data: Dict[str, List[Dict]]):
        """Save training data to JSON files"""
        print("💾 Saving training data...")
        
        # Save individual subject files
        for subject_key, subject_data in training_data.items():
            file_path = self.training_data_dir / f"{subject_key}.json"
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(subject_data, f, indent=2, ensure_ascii=False)
        
        # Save combined file
        combined_file = self.training_data_dir / "all_subjects.json"
        with open(combined_file, 'w', encoding='utf-8') as f:
            json.dump(training_data, f, indent=2, ensure_ascii=False)
        
        # Create training summary
        summary = {
            "total_subjects": len(training_data),
            "total_examples": sum(len(data) for data in training_data.values()),
            "subjects": {
                subject: {
                    "examples": len(data),
                    "difficulties": list(set(ex["difficulty"] for ex in data)),
                    "types": list(set(ex["type"] for ex in data))
                }
                for subject, data in training_data.items()
            },
            "files_created": [
                str(file_path) for file_path in self.training_data_dir.glob("*.json")
            ]
        }
        
        summary_file = self.training_data_dir / "training_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Training data saved to: {self.training_data_dir}")
        print(f"📊 Summary: {summary['total_examples']} examples across {summary['total_subjects']} subjects")
    
    def prepare_all_data(self):
        """Prepare all training data"""
        print("🎯 Preparing comprehensive training data...")
        
        # Extract from database
        training_data = self.extract_from_database()
        
        # Augment data
        augmented_data = self.augment_data(training_data)
        
        # Save data
        self.save_training_data(augmented_data)
        
        print("🎉 Training data preparation completed!")
        return augmented_data

def main():
    """Main function"""
    print("=" * 60)
    print("LearnGPT Lightweight - Training Data Preparation")
    print("=" * 60)
    
    preparator = TrainingDataPreparator()
    training_data = preparator.prepare_all_data()
    
    print("\n📋 Next Steps:")
    print("1. Review the training data in: training_data/")
    print("2. Run LoRA training: python train_lora_adapters.py")
    print("3. Test the trained adapters with your system")

if __name__ == "__main__":
    main()
