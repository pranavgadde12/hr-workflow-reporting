# Contributing to HR Automation Workflow

Thank you for your interest in contributing to the HR Automation Workflow project! This document provides guidelines and instructions for contributing.

## Code of Conduct

We are committed to providing a welcoming and inspiring community for all. Please see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for our code of conduct.

## Getting Started

### Fork the Repository

1. Click the "Fork" button on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/hr-automation-workflow.git
   cd hr-automation-workflow
   ```
3. Add upstream remote:
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/hr-automation-workflow.git
   ```

### Set Up Development Environment

1. Create virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install development dependencies:
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

3. Set up pre-commit hooks:
   ```bash
   pre-commit install
   ```

## Development Workflow

### 1. Create a Branch

Create a feature branch from `main`:
```bash
git checkout -b feature/your-feature-name
```

Branch naming conventions:
- `feature/` - New features
- `bugfix/` - Bug fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring
- `test/` - Test additions

### 2. Make Changes

Follow these guidelines:

**Code Style:**
- Follow PEP 8 style guide
- Use descriptive variable names
- Add docstrings to all functions
- Keep functions small and focused

**Example:**
```python
def submit_request(self, request: Dict[str, Any]) -> str:
    """
    Submit a new workflow request.
    
    Args:
        request: Request data dictionary
        
    Returns:
        Workflow ID (unique identifier)
        
    Raises:
        ValueError: If request data is invalid
    """
    # Implementation
    pass
```

**Testing:**
- Write tests for new functionality
- Ensure existing tests pass
- Aim for >80% code coverage

### 3. Commit Changes

Write clear, descriptive commit messages:

```bash
git commit -m "feat: add approval escalation logic"
git commit -m "fix: resolve request validation bug"
git commit -m "docs: update API documentation"
git commit -m "test: add approval router tests"
```

Commit message format:
```
<type>: <subject>

<body>

<footer>
```

Types:
- `feat:` - A new feature
- `fix:` - A bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Build or dependency changes

### 4. Keep Your Branch Updated

```bash
git fetch upstream
git rebase upstream/main
```

### 5. Push to Your Fork

```bash
git push origin feature/your-feature-name
```

### 6. Create a Pull Request

1. Go to GitHub and create a PR from your branch
2. Fill in the PR template with:
   - Description of changes
   - Related issues
   - Checklist of requirements
   - Testing instructions

**PR Title Format:**
```
[TYPE] Brief description of changes
```

Examples:
- `[FEATURE] Add approval escalation`
- `[BUGFIX] Fix request validation`
- `[DOCS] Update API guide`

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_workflow.py

# Run with coverage
pytest --cov=src --cov-report=html

# Run in verbose mode
pytest -v

# Run specific test
pytest tests/test_workflow.py::test_submit_request -v
```

### Writing Tests

```python
import pytest
from src.workflow_manager import WorkflowManager

class TestWorkflowManager:
    
    @pytest.fixture
    def workflow_manager(self):
        """Create a workflow manager instance for testing."""
        return WorkflowManager()
    
    def test_submit_request(self, workflow_manager):
        """Test request submission."""
        request = {
            'request_id': 'TEST-001',
            'employee_id': 'EMP-001',
            'request_type': 'role_change',
            'new_role': 'Developer',
            'manager_id': 'MGR-001'
        }
        
        workflow_id = workflow_manager.submit_request(request)
        
        assert workflow_id is not None
        assert len(workflow_id) > 0
    
    def test_invalid_request(self, workflow_manager):
        """Test validation of invalid requests."""
        request = {
            'employee_id': 'EMP-001'
            # Missing required fields
        }
        
        with pytest.raises(ValueError):
            workflow_manager.submit_request(request)
```

## Code Quality

### Code Formatting

Using `black`:
```bash
black src/ tests/
```

### Linting

Using `flake8`:
```bash
flake8 src/ tests/
```

### Type Checking

Using `mypy`:
```bash
mypy src/
```

### All Quality Checks

```bash
pytest
black --check src/ tests/
flake8 src/ tests/
mypy src/
```

## Documentation

### Update Documentation

When adding features:
1. Update relevant `.md` files in `docs/`
2. Add docstrings to code
3. Update API documentation if needed
4. Add examples to README if applicable

### Documentation Format

Follow Markdown standards:
- Use clear headings
- Include code examples
- Link to related docs
- Keep technical accuracy

## Issue Reporting

### Bug Report

When reporting bugs, include:
- Clear description
- Steps to reproduce
- Expected behavior
- Actual behavior
- Python version and OS
- Relevant logs/errors

### Feature Request

For feature requests:
- Clear use case
- Proposed solution
- Alternative solutions
- Related issues

## Pull Request Review

### Before Submitting

Ensure:
- [ ] Code follows style guide
- [ ] All tests pass
- [ ] New tests added
- [ ] Documentation updated
- [ ] No breaking changes (or justified)
- [ ] Commit messages are clear
- [ ] No sensitive data in code/comments

### Review Process

1. Maintainers will review your PR
2. Feedback will be provided
3. Make requested changes
4. Push updates to your branch
5. PR will be merged when approved

## Questions?

- Check [README.md](README.md)
- Review [docs/](docs/)
- Open a GitHub discussion
- Email: support@example.com

## Recognition

Contributors are recognized in:
- CHANGELOG.md
- GitHub contributors page
- Release notes

Thank you for contributing! 🎉

---

**Last Updated:** January 2025
