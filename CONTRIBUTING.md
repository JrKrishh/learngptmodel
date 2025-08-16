# Contributing to LearnGPT Lightweight

Thank you for your interest in contributing to LearnGPT Lightweight! This document provides guidelines for contributing to the project.

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- NVIDIA GPU with CUDA support (recommended)
- Git

### Setup Development Environment
```bash
# Clone the repository
git clone https://github.com/yourusername/learngpt-lightweight.git
cd learngpt-lightweight

# Install dependencies
pip install -r requirements.txt

# Set up the database
python setup_db.py
```

## 📝 How to Contribute

### 1. Fork and Clone
1. Fork the repository on GitHub
2. Clone your fork locally
3. Add the original repository as upstream

### 2. Create a Feature Branch
```bash
git checkout -b feature/your-feature-name
```

### 3. Make Your Changes
- Follow the existing code style
- Add tests for new functionality
- Update documentation as needed
- Ensure all tests pass

### 4. Commit Your Changes
```bash
git add .
git commit -m "feat: add new feature description"
```

### 5. Push and Create Pull Request
```bash
git push origin feature/your-feature-name
```

## 🏗️ Project Structure

```
LearnGPT_Lightweight/
├── models/              # Core model implementations
├── adapters/            # LoRA adapters (not in git)
├── training_data/       # Training datasets (not in git)
├── checkpoints/         # Training checkpoints (not in git)
├── config.py           # Configuration
├── app.py              # FastAPI server
├── requirements.txt    # Dependencies
└── docs/               # Documentation
```

## 🧪 Testing

### Run Tests
```bash
# Test the API endpoints
python test_system.py

# Test LoRA adapters
python test_adapters.py

# Run training pipeline
python prepare_training_data.py
python train_lora_simple.py
```

### Code Quality
- Use type hints
- Follow PEP 8 style guide
- Add docstrings to functions and classes
- Keep functions small and focused

## 📚 Documentation

### Adding Documentation
- Update README.md for major changes
- Add docstrings to new functions
- Update API documentation in app.py
- Create new markdown files for new features

### Documentation Standards
- Use clear, concise language
- Include code examples
- Add screenshots for UI changes
- Keep documentation up to date

## 🎯 Areas for Contribution

### High Priority
- [ ] Performance optimization
- [ ] Additional subject adapters
- [ ] Web interface development
- [ ] Mobile app development
- [ ] Multi-language support

### Medium Priority
- [ ] Advanced educational tools
- [ ] Analytics and reporting
- [ ] User management system
- [ ] Content management system

### Low Priority
- [ ] Documentation improvements
- [ ] Code refactoring
- [ ] Test coverage improvements
- [ ] CI/CD pipeline setup

## 🐛 Bug Reports

### Before Submitting
1. Check existing issues
2. Try to reproduce the bug
3. Check if it's a known issue

### Bug Report Template
```markdown
**Bug Description**
Brief description of the issue

**Steps to Reproduce**
1. Step 1
2. Step 2
3. Step 3

**Expected Behavior**
What should happen

**Actual Behavior**
What actually happens

**Environment**
- OS: [e.g., Windows 10]
- Python: [e.g., 3.8.10]
- GPU: [e.g., GTX 1050 Ti]
- CUDA: [e.g., 11.8]

**Additional Information**
Any other relevant details
```

## 💡 Feature Requests

### Feature Request Template
```markdown
**Feature Description**
Brief description of the feature

**Use Case**
Why this feature would be useful

**Proposed Implementation**
How you think it could be implemented

**Alternatives Considered**
Other approaches you've considered
```

## 🤝 Code Review Process

### Review Guidelines
- Be constructive and respectful
- Focus on the code, not the person
- Suggest improvements when possible
- Ask questions if something is unclear

### Review Checklist
- [ ] Code follows project style
- [ ] Tests are included and pass
- [ ] Documentation is updated
- [ ] No breaking changes (or documented)
- [ ] Performance impact considered

## 📄 License

By contributing to LearnGPT Lightweight, you agree that your contributions will be licensed under the MIT License.

## 🎉 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes
- Project documentation

## 📞 Getting Help

- Create an issue for bugs or feature requests
- Join our community discussions
- Check existing documentation
- Review existing issues and pull requests

Thank you for contributing to LearnGPT Lightweight! 🚀
