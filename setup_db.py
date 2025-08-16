"""
Database Setup Script for LearnGPT Lightweight
Initialize all databases and add sample data
"""

import os
import sqlite3
import json
from models.mastery_tracker import MasteryTracker
from models.rag_system import RAGSystem
from config import config

def setup_directories():
    """Create necessary directories"""
    directories = [
        "data",
        "data/vector_db",
        "adapters",
        "logs"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")

def setup_mastery_database():
    """Initialize mastery tracking database"""
    print("Setting up mastery tracking database...")
    
    mastery_tracker = MasteryTracker()
    
    # Add some sample student data
    sample_students = [
        {
            "student_id": "student_001",
            "skill": "ALG.QE.DISC",
            "subject": "math",
            "mastery_level": 0.3,
            "attempts": 5,
            "correct_attempts": 2
        },
        {
            "student_id": "student_001",
            "skill": "GEO.TRIANGLE",
            "subject": "math",
            "mastery_level": 0.7,
            "attempts": 8,
            "correct_attempts": 6
        },
        {
            "student_id": "student_002",
            "skill": "MECH.MOTION",
            "subject": "physics",
            "mastery_level": 0.5,
            "attempts": 3,
            "correct_attempts": 2
        }
    ]
    
    for student_data in sample_students:
        mastery_tracker.update_mastery(
            student_id=student_data["student_id"],
            skill=student_data["skill"],
            subject=student_data["subject"],
            correct=True,  # This will be adjusted based on correct_attempts
            difficulty=2
        )
    
    print("Mastery database initialized with sample data")

def setup_rag_database():
    """Initialize RAG system with sample CBSE content"""
    print("Setting up RAG system with sample content...")
    
    rag_system = RAGSystem()
    
    # Sample CBSE content
    sample_content = [
        {
            "text": "Quadratic equations are polynomial equations of degree 2. The standard form is ax² + bx + c = 0 where a ≠ 0. The discriminant Δ = b² - 4ac determines the nature of roots.",
            "subject": "math",
            "chapter": "algebra",
            "skill": "ALG.QE.DISC",
            "title": "Quadratic Equations",
            "location": "CBSE Class 10, Unit II, Section 3"
        },
        {
            "text": "Linear equations in two variables can be solved using substitution, elimination, or graphical methods. The solution represents the point of intersection of two lines.",
            "subject": "math",
            "chapter": "algebra",
            "skill": "ALG.LINEAR.SOLVE",
            "title": "Linear Equations",
            "location": "CBSE Class 10, Unit II, Section 2"
        },
        {
            "text": "The area of a triangle can be calculated using the formula A = ½ × base × height. For right triangles, the Pythagorean theorem states a² + b² = c².",
            "subject": "math",
            "chapter": "geometry",
            "skill": "GEO.TRIANGLE",
            "title": "Triangle Properties",
            "location": "CBSE Class 10, Unit III, Section 1"
        },
        {
            "text": "Newton's laws of motion describe the relationship between forces and motion. The second law states F = ma, where F is force, m is mass, and a is acceleration.",
            "subject": "physics",
            "chapter": "mechanics",
            "skill": "MECH.MOTION",
            "title": "Newton's Laws",
            "location": "CBSE Class 10, Unit I, Section 2"
        },
        {
            "text": "Light follows the laws of reflection and refraction. The angle of incidence equals the angle of reflection. Snell's law governs refraction.",
            "subject": "physics",
            "chapter": "optics",
            "skill": "OPT.LIGHT",
            "title": "Light Properties",
            "location": "CBSE Class 10, Unit II, Section 1"
        },
        {
            "text": "Chemical equations must be balanced to satisfy the law of conservation of mass. The number of atoms of each element must be equal on both sides.",
            "subject": "chemistry",
            "chapter": "reactions",
            "skill": "CHEM.BALANCE",
            "title": "Balancing Equations",
            "location": "CBSE Class 10, Unit I, Section 3"
        },
        {
            "text": "Cells are the basic structural and functional units of life. They contain organelles like nucleus, mitochondria, and endoplasmic reticulum.",
            "subject": "biology",
            "chapter": "cells",
            "skill": "BIO.CELL.STRUCTURE",
            "title": "Cell Structure",
            "location": "CBSE Class 10, Unit I, Section 1"
        }
    ]
    
    rag_system.add_content(sample_content)
    print("RAG system initialized with sample CBSE content")

def create_sample_adapters():
    """Create sample LoRA adapter directories"""
    print("Creating sample adapter directories...")
    
    adapter_paths = config.SUBJECT_ADAPTERS.values()
    
    for adapter_path in adapter_paths:
        os.makedirs(adapter_path, exist_ok=True)
        
        # Create a placeholder file
        placeholder_file = os.path.join(adapter_path, "README.md")
        with open(placeholder_file, 'w') as f:
            f.write(f"# {os.path.basename(adapter_path)} LoRA Adapter\n\n")
            f.write("This directory will contain the trained LoRA adapter for this subject.\n")
            f.write("To train the adapter, use the training scripts in the training/ directory.\n")
        
        print(f"Created adapter directory: {adapter_path}")

def create_training_data():
    """Create sample training data structure"""
    print("Creating training data structure...")
    
    training_dir = "training"
    os.makedirs(training_dir, exist_ok=True)
    
    # Sample training data for math
    math_training_data = [
        {
            "question": "Solve the quadratic equation x² - 5x + 6 = 0",
            "explanation": "This is a quadratic equation in standard form ax² + bx + c = 0 where a=1, b=-5, c=6. Use factoring or quadratic formula.",
            "worked_example": "x² - 5x + 6 = 0\n(x - 2)(x - 3) = 0\nx = 2 or x = 3",
            "rubric_grade": "A",
            "next_step": "Practice solving quadratic equations by completing the square"
        },
        {
            "question": "Find the area of a triangle with base 6 cm and height 8 cm",
            "explanation": "Use the formula A = ½ × base × height for triangle area.",
            "worked_example": "A = ½ × 6 × 8 = 24 cm²",
            "rubric_grade": "A",
            "next_step": "Practice finding areas of different triangle types"
        }
    ]
    
    # Save training data
    with open(os.path.join(training_dir, "math_training.jsonl"), 'w') as f:
        for item in math_training_data:
            f.write(json.dumps(item) + '\n')
    
    print("Created sample training data")

def create_config_files():
    """Create additional configuration files"""
    print("Creating configuration files...")
    
    # Create .env template
    env_template = """# LearnGPT Lightweight Environment Variables

# Model Configuration
BASE_MODEL=microsoft/DialoGPT-medium
QUANTIZATION=4bit
MAX_SEQUENCE_LENGTH=512

# Hardware Configuration
DEVICE=cuda
GPU_MEMORY_LIMIT=4294967296

# Database Configuration
DATABASE_URL=sqlite:///data/learngpt_lightweight.db

# API Configuration
HOST=0.0.0.0
PORT=8000

# Logging
LOG_LEVEL=INFO
"""
    
    with open(".env.template", 'w') as f:
        f.write(env_template)
    
    # Create training configuration
    training_config = {
        "base_model": "microsoft/DialoGPT-medium",
        "lora_config": {
            "r": 16,
            "lora_alpha": 32,
            "lora_dropout": 0.1,
            "target_modules": ["q_proj", "v_proj"]
        },
        "training_args": {
            "output_dir": "./adapters",
            "num_train_epochs": 3,
            "per_device_train_batch_size": 4,
            "gradient_accumulation_steps": 4,
            "learning_rate": 2e-4,
            "warmup_steps": 100,
            "logging_steps": 10,
            "save_steps": 500
        }
    }
    
    with open("training_config.json", 'w') as f:
        json.dump(training_config, f, indent=2)
    
    print("Created configuration files")

def main():
    """Main setup function"""
    print("Setting up LearnGPT Lightweight...")
    print("=" * 50)
    
    try:
        # Create directories
        setup_directories()
        
        # Setup databases
        setup_mastery_database()
        setup_rag_database()
        
        # Create sample adapters
        create_sample_adapters()
        
        # Create training data
        create_training_data()
        
        # Create config files
        create_config_files()
        
        print("\n" + "=" * 50)
        print("Setup completed successfully!")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Train LoRA adapters: python train_adapters.py")
        print("3. Start the server: python app.py")
        print("4. Access the API at: http://localhost:8000")
        print("5. View API docs at: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"Setup failed: {e}")
        raise

if __name__ == "__main__":
    main()
