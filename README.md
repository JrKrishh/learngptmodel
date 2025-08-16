# 🎓 LearnGPT Lightweight

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-red.svg)](https://pytorch.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GPU](https://img.shields.io/badge/GPU-GTX%201050%20Ti%20Optimized-brightgreen.svg)](https://www.nvidia.com/)
[![LoRA](https://img.shields.io/badge/LoRA-4bit%20Quantized-orange.svg)](https://github.com/microsoft/LoRA)

> **Lightweight AI Tutoring System** - Train and deploy subject-specific AI tutors on modest hardware (GTX 1050 Ti)

## 🚀 Features

- **🎯 Subject-Specific LoRA Adapters** - Fine-tuned for Mathematics & Science (Grades 9-10)
- **⚡ GTX 1050 Ti Optimized** - 4-bit quantization + LoRA for 4GB VRAM
- **🧠 Intelligent Routing** - microsoft/Phi-2 for question classification
- **📚 RAG Integration** - BAAI/bge-small-en-v1.5 for content retrieval
- **🛠️ Educational Tools** - Math solver, unit checker, formula library
- **📊 Mastery Tracking** - SQLite-based progress monitoring
- **🌐 FastAPI Server** - Production-ready REST API
- **📱 Scalable Architecture** - Easy to extend with new subjects

## 🏗️ Architecture

```
Question → Router → RAG → LoRA Adapter → Response
    ↓         ↓      ↓         ↓          ↓
  Input   Subject  Context  Specialized  Structured
         Detection  Retrieval  Model      Output
```

### Components
- **Router**: microsoft/Phi-2 (2.7B) - Question classification
- **RAG**: BAAI/bge-small-en-v1.5 - Content retrieval
- **Base Model**: Qwen2.5-3B-Instruct - Core generation
- **LoRA Adapters**: Subject-specific fine-tuning
- **Tools**: Educational utilities (math, units, formulas)

## 📋 Requirements

### Hardware
- **GPU**: NVIDIA GTX 1050 Ti (4GB VRAM) or better
- **RAM**: 8GB+ system memory
- **Storage**: 10GB+ free space

### Software
- **Python**: 3.8+
- **CUDA**: 11.8+ (for GPU acceleration)
- **OS**: Windows 10/11, Linux, macOS

## 🛠️ Installation

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/learngpt-lightweight.git
cd learngpt-lightweight
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Setup Database
```bash
python setup_db.py
```

### 4. Quick Start
```bash
python quick_start.py
```

## 🎯 Quick Demo

### Start the API Server
```bash
python app.py
```

### Test the System
```bash
python test_system.py
```

### Example API Call
```python
import requests

# Ask a math question
response = requests.post("http://localhost:8000/api/tutor", json={
    "question": "Solve: x² - 5x + 6 = 0",
    "subject": "mathematics",
    "grade": "9"
})

print(response.json())
```

## 📚 Training Your Own Adapters

### 1. Prepare Training Data
```bash
python prepare_training_data.py
```

### 2. Train LoRA Adapters
```bash
python train_lora_simple.py
```

### 3. Test Trained Adapters
```bash
python test_adapters.py
```

## 🏆 Performance Results

### Training Performance
- **Training Time**: ~2 hours for 4 subjects
- **Memory Usage**: <4GB VRAM
- **Model Size**: ~2GB (4-bit quantized)

### Inference Performance
- **Response Time**: ~52 seconds per query
- **Memory Usage**: <4GB VRAM
- **Quality**: Structured, educational responses

### Tested Subjects
- ✅ **Mathematics Grade 9** - Algebra, Geometry, Statistics
- ✅ **Mathematics Grade 10** - Advanced Algebra, Trigonometry
- ✅ **Science Grade 9** - Physics, Chemistry, Biology
- ✅ **Science Grade 10** - Advanced Physics, Chemistry

## 📁 Project Structure

```
LearnGPT_Lightweight/
├── 📁 models/                    # Core model implementations
│   ├── router.py                # Question classification
│   ├── rag_system.py            # Content retrieval
│   ├── tutor_llm.py             # Main tutoring model
│   ├── mastery_tracker.py       # Progress tracking
│   └── tools.py                 # Educational tools
├── 📁 adapters/                 # LoRA adapters (not in git)
│   ├── mathematics_9.lora/      # Grade 9 Math
│   ├── mathematics_10.lora/     # Grade 10 Math
│   ├── science_9.lora/          # Grade 9 Science
│   └── science_10.lora/         # Grade 10 Science
├── 📁 training_data/            # Training datasets (not in git)
├── 📁 checkpoints/              # Training checkpoints (not in git)
├── ⚙️ config.py                 # System configuration
├── 🌐 app.py                    # FastAPI server
├── 🚀 quick_start.py            # One-click setup
├── 📊 test_system.py            # System testing
├── 🧪 test_adapters.py          # Adapter testing
├── 📚 prepare_training_data.py  # Data preparation
├── 🎯 train_lora_simple.py      # LoRA training
└── 📖 README.md                 # This file
```

## 🔧 Configuration

### Hardware Configuration
```python
# config.py
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
GPU_MEMORY_LIMIT = 4 * 1024 * 1024 * 1024  # 4GB for GTX 1050 Ti
```

### Model Configuration
```python
BASE_MODEL = "Qwen/Qwen2.5-3B-Instruct"
ROUTER_MODEL = "microsoft/Phi-2"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
```

## 🌐 API Endpoints

### Core Endpoints
- `POST /api/route` - Question classification
- `POST /api/retrieve` - Content retrieval
- `POST /api/tutor` - Main tutoring endpoint
- `POST /api/grade` - Answer grading
- `POST /api/attempt` - Progress tracking

### Example Usage
```python
# Route a question
route_response = requests.post("http://localhost:8000/api/route", json={
    "question": "What is the quadratic formula?"
})

# Get tutoring response
tutor_response = requests.post("http://localhost:8000/api/tutor", json={
    "question": "Solve: x² - 5x + 6 = 0",
    "subject": "mathematics",
    "grade": "9"
})
```

## 🎓 Educational Features

### Structured Responses
- **Probe Questions** - Guide student thinking
- **Helpful Hints** - Provide guidance without answers
- **Step-by-Step Solutions** - Detailed explanations
- **Next Learning Suggestions** - Progressive recommendations

### Educational Tools
- **Math Solver** - SymPy integration
- **Unit Checker** - Dimensional analysis
- **Formula Library** - Reference materials
- **Code Runner** - Simple code execution

### Mastery Tracking
- **Skill Progress** - Per-concept tracking
- **Misconception Detection** - Error pattern recognition
- **Adaptive Recommendations** - Personalized next steps

## 🚀 Deployment

### Local Development
```bash
python app.py
```

### Production Deployment
```bash
# Using Gunicorn
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker

# Using Docker
docker build -t learngpt-lightweight .
docker run -p 8000:8000 learngpt-lightweight
```

### Environment Variables
```bash
export LEARNGPT_MODEL_PATH="/path/to/models"
export LEARNGPT_DB_PATH="/path/to/database"
export LEARNGPT_LOG_LEVEL="INFO"
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup
```bash
git clone https://github.com/yourusername/learngpt-lightweight.git
cd learngpt-lightweight
pip install -r requirements.txt
python setup_db.py
```

### Running Tests
```bash
python test_system.py
python test_adapters.py
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Qwen Team** - Base model (Qwen2.5-3B-Instruct)
- **Microsoft** - Router model (Phi-2)
- **BAAI** - Embedding model (bge-small-en-v1.5)
- **Hugging Face** - Transformers and PEFT libraries
- **CBSE** - Educational curriculum data

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/learngpt-lightweight/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/learngpt-lightweight/discussions)
- **Documentation**: [Wiki](https://github.com/yourusername/learngpt-lightweight/wiki)

## 🏆 Success Story

This project demonstrates that **sophisticated AI tutoring systems can be built on modest hardware** through smart optimization techniques:

- ✅ **GTX 1050 Ti (4GB VRAM)** - Fully functional
- ✅ **4-bit Quantization** - 75% memory reduction
- ✅ **LoRA Fine-tuning** - Efficient adaptation
- ✅ **Production Ready** - Complete API system

**Perfect for educational institutions, researchers, and developers with limited hardware resources!** 🎓✨

---

**Made with ❤️ for accessible AI education**
