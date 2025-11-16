# Turing Machine Simulator - Makefile
# Build automation and common tasks

.PHONY: help install test clean run-recognizer run-transformer run-palindrome lint format

# Default target
help:
	@echo "Turing Machine Simulator - Available targets:"
	@echo "  make install          - Install dependencies"
	@echo "  make test             - Run test suite"
	@echo "  make clean            - Remove cache files and temporary files"
	@echo "  make run-recognizer   - Run recognizer example (a^n b^n)"
	@echo "  make run-transformer  - Run transformer example (string reversal)"
	@echo "  make run-palindrome   - Run palindrome recognizer"
	@echo "  make lint             - Run code quality checks (if available)"

# Install dependencies
install:
	pip install -r requirements.txt

# Run tests
test:
	python -m pytest tests/ -v

# Run tests with coverage
test-coverage:
	python -m pytest tests/ --cov=. --cov-report=html --cov-report=term

# Clean cache files and temporary files
clean:
	find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -r {} + 2>/dev/null || true
	find . -type d -name ".coverage" -exec rm -r {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -r {} + 2>/dev/null || true
	rm -f *.txt 2>/dev/null || true
	@echo "Clean complete"

# Run recognizer example
run-recognizer:
	python main.py config/recognizer_anbn.yaml --verbose

# Run transformer example
run-transformer:
	python main.py config/transformer_reverse.yaml --verbose

# Run palindrome recognizer
run-palindrome:
	python main.py config/recognizer_palindrome.yaml --verbose

# Show TM info
info-recognizer:
	python main.py config/recognizer_anbn.yaml --info

info-transformer:
	python main.py config/transformer_reverse.yaml --info

info-palindrome:
	python main.py config/recognizer_palindrome.yaml --info

# Lint (if pylint/black available)
lint:
	@echo "Running code quality checks..."
	@if command -v pylint >/dev/null 2>&1; then \
		pylint *.py tests/*.py || true; \
	else \
		echo "pylint not installed. Install with: pip install pylint"; \
	fi
	@if command -v black >/dev/null 2>&1; then \
		black --check *.py tests/*.py || true; \
	else \
		echo "black not installed. Install with: pip install black"; \
	fi

# Format code (if black available)
format:
	@if command -v black >/dev/null 2>&1; then \
		black *.py tests/*.py; \
	else \
		echo "black not installed. Install with: pip install black"; \
	fi


