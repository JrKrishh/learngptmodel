# LearnGPT Lightweight - Deployment Guide

## Overview
This guide covers deploying the LearnGPT Lightweight system on your GTX 1050 Ti (4GB VRAM) with optimal performance settings.

## System Requirements

### Hardware
- **GPU**: NVIDIA GTX 1050 Ti (4GB VRAM)
- **RAM**: 8GB+ system memory
- **Storage**: 10GB+ free space
- **CPU**: Any modern multi-core processor

### Software
- **OS**: Windows 10/11, Linux, or macOS
- **Python**: 3.8+
- **CUDA**: 11.8+ (for GPU acceleration)

## Quick Start

### 1. Clone and Setup
```bash
# Navigate to the lightweight directory
cd LearnGPT_Lightweight

# Install dependencies
pip install -r requirements.txt

# Setup databases and sample data
python setup_db.py
```

### 2. Start the Server
```bash
# Start the FastAPI server
python app.py
```

### 3. Test the System
```bash
# Run comprehensive tests
python test_system.py
```

### 4. Access the API
- **API Base URL**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Configuration

### Environment Variables
Create a `.env` file based on `.env.template`:

```env
# Model Configuration
BASE_MODEL=microsoft/DialoGPT-medium
QUANTIZATION=4bit
MAX_SEQUENCE_LENGTH=512

# Hardware Configuration
DEVICE=cuda
GPU_MEMORY_LIMIT=4294967296

# API Configuration
HOST=0.0.0.0
PORT=8000

# Logging
LOG_LEVEL=INFO
```

### Performance Optimization

#### For GTX 1050 Ti (4GB VRAM)
```python
# In config.py, these settings are optimized for your GPU:
QUANTIZATION = "4bit"  # Reduces memory usage by 75%
BATCH_SIZE = 1         # Single batch for memory efficiency
MAX_SEQUENCE_LENGTH = 512  # Shorter sequences for speed
```

#### Memory Management
- **GPU Memory**: ~3.5GB for model + 0.5GB buffer
- **System RAM**: ~4GB for embeddings + 4GB buffer
- **Swap/Pagefile**: 8GB+ recommended

## API Usage Examples

### 1. Question Classification
```python
import requests

response = requests.post("http://localhost:8000/api/route", json={
    "question": "Solve the quadratic equation x² - 5x + 6 = 0",
    "student_id": "student_001",
    "mode": "practice"
})

print(response.json())
# Output: {"subject": "math", "chapter": "algebra", "skills": ["ALG.QE.DISC"], ...}
```

### 2. Tutoring Response
```python
response = requests.post("http://localhost:8000/api/tutor", json={
    "question": "How do I solve quadratic equations?",
    "student_id": "student_001",
    "mode": "practice"
})

result = response.json()
print(f"Mode: {result['mode']}")
for block in result['blocks']:
    print(f"{block['type']}: {block['text']}")
```

### 3. Mastery Tracking
```python
response = requests.post("http://localhost:8000/api/attempt", json={
    "student_id": "student_001",
    "skill": "ALG.QE.DISC",
    "subject": "math",
    "question": "Solve x² - 4 = 0",
    "correct": True,
    "difficulty": 2
})

print(f"New mastery: {response.json()['new_mastery']}")
```

### 4. Math Tools
```python
# Solve equations
response = requests.post("http://localhost:8000/api/tools/math", json={
    "type": "solve_equation",
    "equation": "x^2 - 5x + 6 = 0",
    "variable": "x"
})

# Unit conversion
response = requests.post("http://localhost:8000/api/tools/units", json={
    "type": "convert",
    "value": 100,
    "from_unit": "cm",
    "to_unit": "m"
})
```

## Training LoRA Adapters

### 1. Prepare Training Data
```bash
# Training data should be in JSONL format
# Example: training/math_training.jsonl
{
    "question": "Solve x² - 5x + 6 = 0",
    "explanation": "This is a quadratic equation...",
    "worked_example": "x² - 5x + 6 = 0\n(x - 2)(x - 3) = 0\nx = 2 or x = 3",
    "rubric_grade": "A",
    "next_step": "Practice solving quadratic equations"
}
```

### 2. Train Subject-Specific Adapters
```bash
# Train math adapter
python train_adapters.py --subject math --data training/math_training.jsonl

# Train physics adapter
python train_adapters.py --subject physics --data training/physics_training.jsonl
```

### 3. Adapter Locations
- **Math**: `adapters/math.lora/`
- **Physics**: `adapters/physics.lora/`
- **Chemistry**: `adapters/chemistry.lora/`
- **Biology**: `adapters/bio.lora/`

## Performance Monitoring

### System Status
```bash
# Check system resources
curl http://localhost:8000/api/status
```

### Expected Performance (GTX 1050 Ti)
- **Response Time**: 1-3 seconds per request
- **Throughput**: 20-30 requests/minute
- **Memory Usage**: 3.5-4GB GPU, 6-8GB RAM
- **Accuracy**: 85-90% for CBSE content

### Performance Tips
1. **Batch Processing**: Use `/api/batch` for multiple questions
2. **Caching**: Responses are cached per session
3. **Concurrent Requests**: Limit to 5-10 simultaneous requests
4. **Memory Management**: Restart server if memory usage exceeds 90%

## Troubleshooting

### Common Issues

#### 1. CUDA Out of Memory
```bash
# Solution: Reduce batch size or sequence length
# Edit config.py:
BATCH_SIZE = 1
MAX_SEQUENCE_LENGTH = 256
```

#### 2. Slow Response Times
```bash
# Solution: Check GPU utilization
nvidia-smi

# If GPU is not being used, check CUDA installation
python -c "import torch; print(torch.cuda.is_available())"
```

#### 3. Model Loading Failures
```bash
# Solution: Clear cache and reinstall
pip uninstall transformers torch
pip install transformers torch --no-cache-dir
```

#### 4. Database Errors
```bash
# Solution: Reinitialize databases
rm -rf data/
python setup_db.py
```

### Logs and Debugging
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python app.py

# Check logs in logs/ directory
tail -f logs/app.log
```

## Production Deployment

### Docker Deployment
```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "app.py"]
```

```bash
# Build and run
docker build -t learngpt-lightweight .
docker run -p 8000:8000 --gpus all learngpt-lightweight
```

### Reverse Proxy (Nginx)
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Systemd Service
```ini
# /etc/systemd/system/learngpt.service
[Unit]
Description=LearnGPT Lightweight
After=network.target

[Service]
Type=simple
User=learngpt
WorkingDirectory=/opt/learngpt
ExecStart=/usr/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

## Scaling Considerations

### Horizontal Scaling
- **Load Balancer**: Distribute requests across multiple instances
- **Shared Database**: Use PostgreSQL instead of SQLite
- **Caching**: Redis for session and response caching

### Vertical Scaling
- **GPU Upgrade**: RTX 3060 (12GB) for 3x performance
- **RAM Upgrade**: 16GB+ for larger batch processing
- **SSD Storage**: Faster model loading and caching

## Security Considerations

### API Security
```python
# Add authentication
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/api/tutor")
async def tutor_question(
    request: QuestionRequest,
    token: str = Depends(security)
):
    # Verify token
    if not verify_token(token):
        raise HTTPException(status_code=401)
    # ... rest of function
```

### Data Privacy
- **Student Data**: Encrypt sensitive information
- **Logs**: Remove PII from logs
- **Backups**: Secure backup procedures

## Monitoring and Analytics

### Metrics to Track
- **Response Time**: Average, 95th percentile
- **Throughput**: Requests per minute
- **Error Rate**: Failed requests percentage
- **Resource Usage**: GPU, CPU, memory utilization
- **Student Progress**: Mastery levels, misconceptions

### Health Checks
```bash
# Automated health check
curl -f http://localhost:8000/health || echo "Service down"

# Performance monitoring
curl http://localhost:8000/api/status | jq '.system'
```

## Support and Maintenance

### Regular Maintenance
- **Weekly**: Check logs for errors
- **Monthly**: Update dependencies
- **Quarterly**: Retrain adapters with new data
- **Annually**: Full system audit

### Backup Strategy
```bash
# Database backup
sqlite3 data/mastery.db ".backup backup/mastery_$(date +%Y%m%d).db"

# Model backup
cp -r adapters/ backup/adapters_$(date +%Y%m%d)/
```

## Conclusion

The LearnGPT Lightweight system is optimized for your GTX 1050 Ti and provides excellent performance for educational tutoring. Follow this guide for successful deployment and maintenance.

For additional support, check the troubleshooting section or refer to the API documentation at http://localhost:8000/docs.
