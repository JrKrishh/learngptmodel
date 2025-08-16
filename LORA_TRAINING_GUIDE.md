# 🎯 LearnGPT Lightweight - LoRA Fine-tuning Guide

## Overview

This guide will help you fine-tune the Qwen2.5-3B-Instruct model with subject-specific LoRA adapters using your existing CBSE curriculum data.

## 🚀 Quick Start

### 1. Prepare Training Data
```bash
python prepare_training_data.py
```

### 2. Train LoRA Adapters
```bash
python train_lora_adapters.py
```

### 3. Test the Trained Adapters
```bash
python test_adapters.py
```

## 📊 Training Data Structure

The system extracts training data from your existing database with the following structure:

### Database Schema
- **Subject**: Mathematics, Science, English, Social Studies
- **Chapter**: Subject-specific chapters (e.g., Algebra, Geometry, Physics, Chemistry)
- **Topic**: Specific topics within chapters
- **Example**: Worked examples with problems, solutions, and explanations
- **Question**: Practice questions with rubrics

### Training Examples
Each training example includes:
- **Prompt**: Structured tutoring prompt with context
- **Response**: Structured response with probing questions, hints, and solution outlines
- **Metadata**: Subject, chapter, topic, difficulty, grade level

## 🎯 LoRA Configuration

### Base Model
- **Model**: Qwen/Qwen2.5-3B-Instruct
- **Quantization**: 4-bit (QLoRA)
- **Memory Usage**: ~2.5GB VRAM

### LoRA Parameters
```python
LORA_R = 16              # Rank of LoRA matrices
LORA_ALPHA = 32          # Scaling factor
LORA_DROPOUT = 0.1       # Dropout rate
```

### Target Modules
- `q_proj`: Query projection
- `v_proj`: Value projection  
- `k_proj`: Key projection
- `o_proj`: Output projection

## 📈 Training Process

### 1. Data Extraction
- Connects to your existing LearnGPT database
- Extracts examples and questions for each subject
- Creates structured training examples

### 2. Data Augmentation
- Creates difficulty variations (easy, medium, hard)
- Generates topic variations
- Expands training set for better coverage

### 3. LoRA Training
- Loads base model with 4-bit quantization
- Applies LoRA adapters to target modules
- Trains for 3 epochs with gradient accumulation
- Saves subject-specific adapters

## 🎓 Subject-Specific Adapters

### Mathematics
- **Topics**: Algebra, Geometry, Trigonometry, Statistics
- **Examples**: Equations, formulas, problem-solving
- **Adapter**: `adapters/mathematics_9.lora`, `adapters/mathematics_10.lora`

### Science
- **Topics**: Physics, Chemistry, Biology
- **Examples**: Laws, reactions, processes
- **Adapter**: `adapters/science_9.lora`, `adapters/science_10.lora`

### English
- **Topics**: Literature, Grammar, Writing
- **Examples**: Text analysis, composition
- **Adapter**: `adapters/english_9.lora`, `adapters/english_10.lora`

### Social Studies
- **Topics**: History, Geography, Civics
- **Examples**: Events, concepts, analysis
- **Adapter**: `adapters/social_studies_9.lora`, `adapters/social_studies_10.lora`

## ⚙️ Training Configuration

### Hardware Requirements
- **Minimum**: GTX 1050 Ti (4GB VRAM)
- **Recommended**: RTX 3060+ (8GB VRAM)
- **RAM**: 8GB+ system memory

### Training Parameters
```python
num_train_epochs = 3
per_device_train_batch_size = 2
gradient_accumulation_steps = 4
learning_rate = 2e-4
warmup_steps = 100
```

### Memory Optimization
- 4-bit quantization (QLoRA)
- Gradient checkpointing
- CPU offloading for large models
- Mixed precision training (fp16)

## 📁 File Structure

```
LearnGPT_Lightweight/
├── training_data/           # Prepared training data
│   ├── mathematics_9.json
│   ├── mathematics_10.json
│   ├── science_9.json
│   ├── science_10.json
│   └── training_summary.json
├── adapters/               # Trained LoRA adapters
│   ├── mathematics_9.lora/
│   ├── mathematics_10.lora/
│   ├── science_9.lora/
│   └── science_10.lora/
├── checkpoints/           # Training checkpoints
├── logs/                 # Training logs
├── prepare_training_data.py
├── train_lora_adapters.py
└── LORA_TRAINING_GUIDE.md
```

## 🔧 Customization

### Adding New Subjects
1. Add subject to your database
2. Run data preparation script
3. Train new adapter

### Modifying Training Parameters
Edit `config.py`:
```python
# LoRA Configuration
LORA_R = 32              # Increase for more capacity
LORA_ALPHA = 64          # Increase scaling
LORA_DROPOUT = 0.2       # Increase dropout

# Training Configuration
MAX_SEQUENCE_LENGTH = 4096  # Increase for longer sequences
```

### Custom Training Data
1. Create custom JSON files in `training_data/`
2. Follow the same structure as existing files
3. Run training script

## 📊 Monitoring Training

### Logs
- Training logs saved in `logs/`
- Checkpoint saves in `checkpoints/`
- Training summary in `training_summary.json`

### Metrics
- **Loss**: Training and validation loss
- **Accuracy**: Model performance on validation set
- **Memory**: GPU memory usage
- **Speed**: Training iterations per second

## 🧪 Testing Adapters

### Load and Test
```python
from models.tutor_llm import TutorLLM

# Initialize tutor
tutor = TutorLLM()

# Switch to subject adapter
tutor.switch_adapter("mathematics_9")

# Generate response
response = tutor.generate_response(
    question="Solve x² - 5x + 6 = 0",
    context=[],
    mode="practice"
)
```

### Evaluation Metrics
- **Response Quality**: Structured output adherence
- **Subject Accuracy**: Domain-specific knowledge
- **Tutoring Effectiveness**: Probing questions and hints
- **Response Time**: Inference speed

## 🚨 Troubleshooting

### Common Issues

#### Out of Memory (OOM)
```bash
# Reduce batch size
per_device_train_batch_size = 1

# Increase gradient accumulation
gradient_accumulation_steps = 8

# Enable CPU offloading
device_map = "auto"
```

#### Slow Training
```bash
# Enable mixed precision
fp16 = True

# Reduce sequence length
max_length = 1024

# Use gradient checkpointing
gradient_checkpointing = True
```

#### Poor Quality Responses
```bash
# Increase training epochs
num_train_epochs = 5

# Increase LoRA rank
LORA_R = 32

# Add more training data
# Review data quality
```

### Performance Optimization

#### For GTX 1050 Ti
- Use 4-bit quantization
- Small batch sizes (1-2)
- Gradient accumulation (4-8 steps)
- CPU offloading for large models

#### For RTX 3060+
- 8-bit quantization possible
- Larger batch sizes (4-8)
- Faster training with more VRAM

## 📈 Expected Results

### Training Time
- **GTX 1050 Ti**: 2-4 hours per subject
- **RTX 3060+**: 1-2 hours per subject
- **Total**: 8-16 hours for all subjects

### Quality Improvements
- **Subject Accuracy**: +30-40% improvement
- **Response Structure**: Better adherence to format
- **Tutoring Quality**: More relevant probing questions
- **Domain Knowledge**: Subject-specific expertise

### Memory Usage
- **Base Model**: ~2.5GB VRAM
- **LoRA Adapters**: ~50MB each
- **Total**: ~3GB VRAM (with one adapter loaded)

## 🎉 Next Steps

### After Training
1. **Test Adapters**: Run evaluation scripts
2. **Deploy**: Integrate with your tutoring system
3. **Monitor**: Track performance in production
4. **Iterate**: Collect feedback and retrain

### Advanced Features
- **Multi-subject Adapters**: Combined subject training
- **Curriculum Progression**: Grade-level specific adapters
- **Personalization**: Student-specific fine-tuning
- **Continuous Learning**: Online adaptation

## 📚 Additional Resources

### Documentation
- [PEFT Documentation](https://huggingface.co/docs/peft)
- [QLoRA Paper](https://arxiv.org/abs/2305.14314)
- [Transformers Documentation](https://huggingface.co/docs/transformers)

### Community
- [Hugging Face Forums](https://discuss.huggingface.co/)
- [PEFT GitHub](https://github.com/huggingface/peft)
- [LearnGPT Community](https://github.com/your-repo)

---

**Happy Training! 🚀**

Your Qwen2.5-3B-Instruct model will now be fine-tuned with your CBSE curriculum data, providing expert tutoring capabilities for each subject.
