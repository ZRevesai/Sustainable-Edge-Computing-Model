# Contributing to Sustainable Edge Computing Model

Thank you for your interest in contributing to this project! This document provides guidelines for contributing to the Sustainable Edge Computing Model.

## How to Contribute

### Reporting Issues

If you find a bug or have a suggestion:

1. Check if the issue already exists in the issue tracker
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce (for bugs)
   - Expected vs. actual behavior
   - Environment details (OS, Python version, etc.)
   - Relevant logs or screenshots

### Suggesting Enhancements

We welcome suggestions for improvements:

1. Open an issue with the "enhancement" label
2. Describe the enhancement and its benefits
3. Provide use cases and examples
4. Consider implementation approaches

### Contributing Code

#### Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/your-username/Sustainable-Edge-Computing-Model.git
   cd Sustainable-Edge-Computing-Model
   ```

3. Set up development environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

4. Create a branch for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

#### Development Guidelines

**Code Style:**
- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and modular

**Testing:**
- Write tests for new features
- Ensure all tests pass before submitting:
  ```bash
  pytest tests/ -v
  ```
- Aim for >80% code coverage

**Documentation:**
- Update relevant documentation
- Add docstrings to new code
- Update README if adding new features
- Include examples for new functionality

**Commits:**
- Write clear, descriptive commit messages
- Use present tense ("Add feature" not "Added feature")
- Reference issue numbers when applicable
- Keep commits focused and atomic

#### Submitting Changes

1. Ensure all tests pass
2. Update documentation as needed
3. Commit your changes:
   ```bash
   git add .
   git commit -m "Add feature: clear description"
   ```

4. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

5. Create a Pull Request:
   - Provide a clear title and description
   - Reference related issues
   - Describe testing performed
   - Include screenshots if relevant

### Contributing Documentation

Documentation contributions are highly valued:

- Fix typos and improve clarity
- Add examples and tutorials
- Translate documentation
- Create video tutorials or guides

### Sharing Experiences

If you've deployed this system:

- Share your deployment story
- Document lessons learned
- Contribute configuration examples
- Present at conferences or workshops

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive experience for everyone.

### Expected Behavior

- Be respectful and inclusive
- Welcome newcomers
- Assume good intentions
- Give and receive constructive feedback gracefully
- Focus on what is best for the community

### Unacceptable Behavior

- Harassment or discriminatory language
- Trolling or insulting comments
- Personal or political attacks
- Publishing others' private information

### Enforcement

Violations may result in temporary or permanent exclusion from the project.

## Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes
- Academic publications (for significant contributions)

## Questions?

Contact the maintainers:
- Email: revesaiz@rcu.ac.zw
- Open an issue with the "question" label

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for helping make edge computing more sustainable and accessible!
