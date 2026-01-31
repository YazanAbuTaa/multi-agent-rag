# Contributing to Genie Multi-Agent RAG System

Thank you for considering contributing to the Genie Multi-Agent RAG System! This document provides guidelines and instructions for contributing.

## Code of Conduct

Please be respectful and professional in all interactions. We aim to maintain a welcoming and inclusive environment.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. If not, create a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - System information (OS, Python version, etc.)
   - Relevant logs or screenshots

### Suggesting Enhancements

1. Check if the enhancement has been suggested
2. Create a new issue with:
   - Clear description of the enhancement
   - Use cases and benefits
   - Potential implementation approach

### Pull Requests

1. **Fork the repository**

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow the coding standards (see below)
   - Add tests for new functionality
   - Update documentation as needed

4. **Test your changes**
   ```bash
   pytest
   ```

5. **Commit your changes**
   ```bash
   git commit -m "Add feature: brief description"
   ```
   
   Follow conventional commits:
   - `feat:` for new features
   - `fix:` for bug fixes
   - `docs:` for documentation
   - `test:` for tests
   - `refactor:` for refactoring

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**
   - Provide a clear description
   - Link related issues
   - Wait for review

## Coding Standards

### Python Style

- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use meaningful variable names

### Code Quality Tools

We use the following tools (run automatically with pre-commit):

```bash
# Format code
black .

# Lint code
ruff check .

# Type checking
mypy src/
```

### Documentation

- Add docstrings to all functions and classes
- Use Google-style docstrings
- Update README.md if adding features
- Add/update tests

Example docstring:
```python
def process_message(message: str, user_id: str) -> dict:
    """
    Process a user message through the multi-agent system.
    
    Args:
        message: The user's message text
        user_id: Unique identifier for the user
        
    Returns:
        Dictionary containing the response and widgets
        
    Raises:
        ValueError: If message is empty
        APIError: If external API fails
    """
    pass
```

### Testing

- Write tests for all new functionality
- Aim for >80% code coverage
- Use pytest fixtures for common test data
- Mock external API calls

Test structure:
```python
class TestMyFeature:
    """Test suite for my feature."""
    
    def test_normal_case(self):
        """Should handle normal case correctly."""
        # Arrange
        # Act
        # Assert
        
    def test_edge_case(self):
        """Should handle edge case correctly."""
        pass
        
    def test_error_case(self):
        """Should handle errors gracefully."""
        pass
```

## Development Workflow

1. **Set up development environment**
   ```bash
   ./scripts/setup.sh
   source .venv/bin/activate
   ```

2. **Install pre-commit hooks**
   ```bash
   pre-commit install
   ```

3. **Make changes and test**
   ```bash
   pytest
   ```

4. **Submit pull request**

## Project Structure

```
src/
├── api/          # API endpoints
├── agents/       # Agent implementations
├── widgets/      # Widget formatters
├── config/       # Configuration
└── utils/        # Utilities

tests/
├── unit/         # Unit tests
├── integration/  # Integration tests
└── e2e/          # End-to-end tests
```

## Adding New Agents

1. Create agent file in `src/agents/`
2. Inherit from `BaseAgent`
3. Implement `process()` method
4. Register in supervisor
5. Add tests
6. Update documentation

## Adding New Widgets

1. Define widget type in `src/widgets/types.py`
2. Add formatter method in `src/widgets/formatters.py`
3. Add tests
4. Update documentation

## Review Process

1. All PRs require review from maintainers
2. CI/CD must pass (tests, linting)
3. Documentation must be updated
4. Breaking changes require discussion

## Questions?

Feel free to:
- Open an issue for discussion
- Ask in pull request comments
- Contact maintainers

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing! 🎉
