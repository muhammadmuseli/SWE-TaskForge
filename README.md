# SWE TaskForge

### Software Engineering Evaluation & Code Quality Studio

## Overview

SWE TaskForge is a Python-based software engineering evaluation platform designed to support AI model assessment, coding task creation, automated solution verification, regression analysis, and multilingual code diagnostics.

The platform combines multiple software engineering tools within a unified, interactive web dashboard, providing a structured environment for analyzing code quality, comparing solutions, and evaluating AI-generated software implementations.

## Key Features

### 1. Report Comparison

- Compare software engineering evaluation reports.
- Identify performance improvements and regressions.
- Analyze model resolution rates.
- Filter and inspect individual task results.
- Export evaluation reports in JSON and CSV formats.

### 2. SWE Task Designer

- Create structured software engineering task specifications.
- Define problem statements and expected behavior.
- Specify measurable acceptance criteria.
- Configure Fail-to-Pass and Pass-to-Pass test identifiers.
- Validate and export task specifications.

### 3. Verification Lab

- Compare baseline, reference, and candidate implementations.
- Execute deterministic tests on bundled coding tasks.
- Analyze code patches and implementation differences.
- Verify functional correctness.
- Identify regression failures.
- Evaluate solutions against predefined requirements.

### 4. Code Analyzer

- Perform static analysis of Python source code.
- Detect syntax and indentation errors.
- Identify selected undefined-variable issues.
- Highlight problematic code locations.
- Provide diagnostic explanations and suggested corrections.
- Support multilingual diagnostics in English, German, and Arabic.

### 5. Evaluation History

- Store evaluation results using SQLite.
- Retrieve previous evaluation sessions.
- Review historical performance data.
- Export stored evaluation records.

### 6. Repository Workspace

- Organize access to GitHub repositories.
- Navigate repository issues and pull requests.
- Access commit history and repository information.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and evaluation logic |
| Streamlit | Interactive web dashboard |
| SQLite | Local data persistence |
| Python AST | Static code analysis |
| Python Symbol Table | Source code scope analysis |
| Unittest | Automated software testing |
| Git | Version control |
| Docker | Application containerization |
| GitHub Actions | Continuous integration |
| JSON & CSV | Data exchange and reporting |

## Project Architecture

SWE TaskForge follows a modular architecture that separates presentation, evaluation logic, static analysis, and data persistence.

```
SWE-TaskForge/
├── app.py
├── analyzer.py
├── compare.py
├── verifier.py
├── task_design.py
├── history.py
├── examples/
├── lab/
├── tests/
├── .github/
├── Dockerfile
├── requirements.txt
├── START_WINDOWS.bat
└── README.md
```

## Evaluation Methodology

The verification engine evaluates three implementations:

- **Baseline:** The original implementation containing a defined defect.
- **Reference:** An implementation designed to satisfy the task requirements.
- **Candidate:** An alternative implementation submitted for evaluation.

The evaluation process applies two complementary testing strategies:

### Fail-to-Pass

Verifies that previously failing tests pass after a proposed correction.

### Pass-to-Pass

Verifies that existing functionality remains intact after changes are introduced.

Together, these strategies provide a structured approach to functional correctness and regression detection.

## Installation

Clone the repository:

```bash
git clone https://github.com/muhammadmuseli/SWE-TaskForge.git
cd SWE-TaskForge
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Application

```bash
python -m streamlit run app.py
```

Open the dashboard in your browser:

http://localhost:8501

## Automated Testing

Execute the test suite:

```bash
python -m unittest discover -s tests -v
```

## Use Cases

- AI-generated code evaluation
- Software engineering task design
- Reference solution verification
- Regression testing
- Python code diagnostics
- LLM performance analysis
- Software quality assurance
- AI coding benchmark analysis

## Project Objectives

SWE TaskForge aims to improve the reliability, consistency, and transparency of software engineering evaluation through structured task specifications, deterministic testing, static analysis, and interactive performance reporting.

The project brings together software engineering and AI evaluation methodologies to support systematic analysis of software solutions and code quality.

## Author

**Muhammad Museli**

GitHub: https://github.com/muhammadmuseli
