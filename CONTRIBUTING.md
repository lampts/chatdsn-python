# Contributing to ChatDSN Python

Thank you for your interest in contributing to ChatDSN! This document provides guidelines for contributing to this project.

## 🎯 Project Philosophy

ChatDSN Python is designed with these core principles:

1. **Minimal Dependencies** - Only add dependencies when absolutely necessary
2. **Readability First** - Code should be self-documenting and educational
3. **Type Safety** - Full type hints for all functions and methods
4. **Standard Library** - Prefer standard library over external packages
5. **Simplicity** - Keep it simple enough to understand and modify

## 🚀 Getting Started

### Setup Development Environment

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/chatdsn-python.git
   cd chatdsn-python
   ```

3. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

5. Create a branch for your feature:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## 📝 Coding Standards

### Python Style

- Follow [PEP 8](https://pep8.org/)
- Use [Black](https://black.readthedocs.io/) for formatting (line length: 100)
- Use [flake8](https://flake8.pycqa.org/) for linting
- Use [mypy](http://mypy-lang.org/) for type checking

### Code Quality Checks

Before committing, run:

```bash
# Format code
black chatdsn/ tests/

# Lint
flake8 chatdsn/ tests/

# Type check
mypy chatdsn/

# Run tests
pytest
```

### Type Hints

All functions must have type hints:

```python
def calculate_quantity(margin: float, leverage: int, price: float) -> float:
    """Calculate position quantity."""
    return (margin * leverage) / price
```

### Docstrings

Use clear, concise docstrings:

```python
def open_position(self, position: Position) -> bool:
    """
    Open a new trading position.

    Args:
        position: Position details including coin, side, leverage, etc.

    Returns:
        True if position opened successfully, False otherwise.
    """
    # Implementation
```

## 🧪 Testing

### Writing Tests

- Place tests in the `tests/` directory
- Use pytest fixtures for common setup
- Aim for >80% code coverage
- Test both success and failure cases

Example test:

```python
def test_calculate_quantity():
    """Test quantity calculation."""
    manager = CapitalManager(mode="proportional", total_margin=1000)
    position = Position(
        coin="BTCUSDT",
        leverage=10,
        margin=100,
        # ... other fields
    )

    quantity = manager.calculate_quantity(position, 100, 50000)
    assert quantity == 0.02  # (100 * 10) / 50000
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=chatdsn --cov-report=html

# Run specific test
pytest tests/test_capital.py::test_calculate_quantity

# Run in verbose mode
pytest -v
```

## 📚 Documentation

### README Updates

- Keep README.md up to date with new features
- Add examples for new functionality
- Update installation instructions if needed

### Code Comments

- Write comments for complex logic
- Explain *why*, not *what*
- Keep comments concise and relevant

```python
# Good: Explains why
# Use HMAC-SHA256 to prevent request tampering
signature = hmac.new(secret, message, hashlib.sha256)

# Bad: Explains what (obvious from code)
# Create a signature
signature = hmac.new(secret, message, hashlib.sha256)
```

## 🔧 Adding New Features

### New Data Provider

1. Inherit from `DataProvider`:
   ```python
   from chatdsn.api import DataProvider

   class MyProvider(DataProvider):
       def get_agent_positions(self, agent_name: str):
           # Implementation
           pass

       def list_available_agents(self):
           # Implementation
           pass
   ```

2. Add tests in `tests/test_providers.py`
3. Document usage in README
4. Add example in `examples/` directory

### New CLI Command

1. Add command to `chatdsn/cli.py`:
   ```python
   @cli.command()
   @click.argument("arg_name")
   @click.option("--option", help="Description")
   def my_command(arg_name: str, option: str):
       """Description of command."""
       # Implementation
   ```

2. Update README with command documentation
3. Add tests if command has complex logic

## 🐛 Bug Reports

### Before Submitting

- Check if bug already reported in [Issues](https://github.com/lampts/chatdsn-python/issues)
- Verify it's not a configuration issue
- Test with the latest version

### Bug Report Template

```markdown
**Describe the bug**
A clear description of what the bug is.

**To Reproduce**
Steps to reproduce:
1. Run command '...'
2. With config '...'
3. See error

**Expected behavior**
What you expected to happen.

**Environment**
- OS: [e.g., Ubuntu 22.04]
- Python version: [e.g., 3.10.5]
- ChatDSN version: [e.g., 2.0.0]

**Logs**
```
Paste relevant logs here
```
```

## 🎉 Pull Request Process

1. **Update Documentation**
   - Update README if adding features
   - Add docstrings to new functions
   - Update CHANGELOG.md

2. **Run Quality Checks**
   ```bash
   black chatdsn/ tests/
   flake8 chatdsn/ tests/
   mypy chatdsn/
   pytest
   ```

3. **Commit Guidelines**
   - Use clear, descriptive commit messages
   - Start with verb: "Add", "Fix", "Update", "Remove"
   - Reference issue numbers if applicable

   ```bash
   git commit -m "Add OKX data provider support (#123)"
   ```

4. **Create Pull Request**
   - Fill out PR template
   - Link related issues
   - Request review from maintainers

5. **PR Review**
   - Address review comments
   - Keep discussion focused and professional
   - Update PR as needed

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] Added new tests for feature
- [ ] Updated existing tests

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-reviewed code
- [ ] Commented complex code
- [ ] Updated documentation
- [ ] No new warnings
```

## 🚫 What We Won't Accept

- **Heavy Dependencies**: Avoid adding large libraries
- **Breaking Changes**: Without strong justification
- **Uncommented Complex Code**: Must be documented
- **Untested Code**: All features need tests
- **Duplicate Features**: Check existing functionality first

## 💡 Feature Requests

Have an idea? Great! Please:

1. Check existing issues and discussions
2. Open an issue with:
   - Clear description of feature
   - Use cases and benefits
   - Proposed implementation (optional)
   - Willingness to contribute code

## 📞 Getting Help

- **Questions**: [GitHub Discussions](https://github.com/lampts/chatdsn-python/discussions)
- **Bugs**: [GitHub Issues](https://github.com/lampts/chatdsn-python/issues)
- **Chat**: Join our community (link TBD)

## 🏆 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Appreciated in the community!

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to ChatDSN! Every contribution, no matter how small, is valuable.** 🙏
