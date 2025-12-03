# Contributing to Mini Google Search Engine

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/googlesearchquery.git`
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `source venv/bin/activate` (or `venv\Scripts\activate` on Windows)
5. Install dependencies: `pip install -r requirements.txt`

## Development Workflow

### Running Tests
```bash
python -m unittest tests.test_engine -v
```

### Running the Search Engine
```bash
python main.py --mode api --port 5000
```

### Running Evaluation
```bash
python eval/run_evaluation.py
```

### Scalability Testing
```bash
python scalability_test.py
```

## Code Style Guidelines

- Follow PEP 8 style guide
- Use type hints for all functions
- Add docstrings to all classes and public methods
- Keep functions focused and under 50 lines where possible
- Write tests for new functionality

## Commit Messages

- Use clear, descriptive commit messages
- Format: `[category] Brief description`
- Examples: `[feature] Add semantic search`, `[fix] Resolve query parser stemming issue`, `[docs] Update README`

## Adding New Features

1. Create a new branch: `git checkout -b feature/your-feature-name`
2. Implement your changes with tests
3. Ensure all tests pass: `python -m unittest tests.test_engine -v`
4. Update documentation if needed
5. Submit a pull request with a clear description

## Areas for Contribution

### High Priority
- Distributed indexing and sharding
- Learning-to-rank algorithms (LambdaMART, RankNet)
- Semantic search with embeddings
- Multi-language support

### Medium Priority
- Advanced caching with Redis
- Query log analysis
- Performance optimization
- Additional evaluation metrics

### Documentation
- Code examples
- Deployment guides
- Architecture diagrams
- Tutorial articles

## Bug Reports

When reporting bugs, please include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Relevant logs or error messages

## Questions?

Feel free to open an issue or reach out to the maintainers.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
