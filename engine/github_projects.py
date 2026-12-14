"""
Fetch project ideas from GitHub project-based learning repositories.
"""
import json
import subprocess
from dataclasses import dataclass
from typing import Any


@dataclass
class GitHubProjectSource:
    name: str
    repo: str
    path: str
    language: str
    license: str
    description: str


PROJECT_SOURCES = [
    GitHubProjectSource(
        name="practical-python",
        repo="daveci/practical-python-projects",
        path="projects",
        language="python",
        license="MIT",
        description="12 practical Python projects with tests",
    ),
    GitHubProjectSource(
        name="build-your-own-x",
        repo="codecrafters-io/build-your-own-x",
        path="",
        language="all",
        license="MIT",
        description="Build your own Redis, Docker, Git, etc.",
    ),
    GitHubProjectSource(
        name="python-projects",
        repo="karan/Projects",
        path="Projects",
        language="python",
        license="MIT",
        description="Classic project list with solutions",
    ),
    GitHubProjectSource(
        name="c-projects",
        repo="rby90/project-based-tutorials-in-c",
        path="",
        language="c",
        license="MIT",
        description="C project tutorials",
    ),
    GitHubProjectSource(
        name="java-projects",
        repo="tssovi/java-project-based-learning",
        path="",
        language="java",
        license="MIT",
        description="Java project-based learning",
    ),
]


def fetch_project_ideas(language: str, max_projects: int = 20) -> list[dict]:
    """Fetch and parse project ideas from GitHub sources."""
    ideas = []

    for source in PROJECT_SOURCES:
        if source.language != "all" and source.language != language:
            continue

        try:
            cmd = ["gh", "api", f"repos/{source.repo}/contents/{source.path}"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                contents = json.loads(result.stdout)
                for item in contents:
                    if item["type"] == "dir":
                        ideas.append({
                            "source": source.name,
                            "name": item["name"],
                            "path": item["path"],
                            "url": item["html_url"],
                            "language": language,
                            "description": f"Project from {source.name}",
                        })
        except Exception:
            continue

    return ideas[:max_projects]


def convert_to_hxh_project(github_project: dict, language: str) -> dict:
    """Convert a GitHub project to HxH project.toml format.

    Uses heuristics to analyze the GitHub project and generate:
    1. Project metadata (title, type, required_level, etc.)
    2. Narrative description
    3. Structure (entry point, files)
    4. Requirements (skills needed)
    5. Grading configuration (test suites with weights)
    6. Progressive hints (4 attempts max)
    7. Validation hints per language
    """
    import re

    name = github_project.get("name", "Untitled Project")
    repo = github_project.get("repo", "")
    path = github_project.get("path", "")
    description = github_project.get("description", "")
    url = github_project.get("url", "")

    # Generate project_id from name (sanitize for filesystem)
    project_id = re.sub(r'[^a-zA-Z0-9_-]', '-', name.lower())
    project_id = re.sub(r'-+', '-', project_id).strip('-')

    # Determine project type based on repo/source
    source_name = github_project.get("source", "")
    project_type = "capstone" if "capstone" in source_name.lower() or "build-your-own" in source_name.lower() else "project"

    # Estimate required level based on complexity indicators
    required_level = estimate_required_level(github_project, language)

    # Generate narrative
    narrative = generate_narrative(name, description, language, source_name)

    # Generate structure
    structure = generate_structure(language, project_type)

    # Generate requirements/skills
    skills = infer_skills(github_project, language)

    # Generate grading config
    grading = generate_grading_config(language, project_type)

    # Generate progressive hints
    hints = generate_progressive_hints(language, project_type, skills)

    # Generate validation hints per language
    validation_hints = generate_validation_hints(language, skills)

    return {
        "metadata": {
            "project_id": project_id,
            "title": name,
            "project_type": project_type,
            "required_level": required_level,
            "max_attempts": 4,
            "estimated_hours": estimate_hours(project_type, len(skills)),
        },
        "narrative": {"text": narrative},
        "structure": structure,
        "requirements": {"skills": skills},
        "grading": grading,
        "hints": hints,
        "validation_hints": validation_hints,
    }


def estimate_required_level(github_project: dict, language: str) -> int:
    """Estimate required curriculum level based on project complexity."""
    name = github_project.get("name", "").lower()
    description = github_project.get("description", "").lower()
    source = github_project.get("source", "").lower()

    # Keywords that suggest higher levels
    advanced_keywords = ["async", "thread", "network", "database", "orm", "web", "api", "server", "concurrent", "distributed"]
    intermediate_keywords = ["class", "object", "inheritance", "interface", "generic", "collection", "stream", "lambda", "file", "json", "error", "exception"]
    basic_keywords = ["variable", "loop", "function", "array", "list", "string", "input", "output", "print", "condition"]

    text = f"{name} {description} {source}"

    advanced_count = sum(1 for kw in advanced_keywords if kw in text)
    intermediate_count = sum(1 for kw in intermediate_keywords if kw in text)
    basic_count = sum(1 for kw in basic_keywords if kw in text)

    if advanced_count >= 2:
        return 10  # Capstone level
    elif advanced_count >= 1 or intermediate_count >= 3:
        return 8
    elif intermediate_count >= 1:
        return 5
    else:
        return 3


def generate_narrative(name: str, description: str, language: str, source: str) -> str:
    """Generate a Hunter-themed narrative for the project."""
    return f"""Build a {language} application: {name}.

{description}

This project is adapted from {source} (GitHub).
As a Hunter, you must implement this system to track and manage your targets.

Requirements:
1. Implement the core functionality as described
2. Handle errors gracefully
3. Persist data appropriately
4. Write clean, well-structured code

This synthesizes multiple curriculum levels - apply what you've learned!"""


def generate_structure(language: str, project_type: str) -> dict:
    """Generate project structure based on language."""
    if language == "python":
        return {
            "entry_point": "main.py",
            "files": [
                "main.py",
                "models/__init__.py",
                "models/domain.py",
                "services/__init__.py",
                "services/core.py",
                "tests/__init__.py",
                "tests/test_core.py",
                "tests/test_integration.py",
            ]
        }
    elif language == "c":
        return {
            "entry_point": "main.c",
            "files": [
                "main.c",
                "include/domain.h",
                "src/domain.c",
                "src/core.c",
                "tests/test_core.c",
            ]
        }
    elif language == "java":
        return {
            "entry_point": "Main.java",
            "files": [
                "Main.java",
                "model/Domain.java",
                "service/CoreService.java",
                "test/CoreServiceTest.java",
            ]
        }
    else:
        return {"entry_point": "main", "files": ["main"]}


def infer_skills(github_project: dict, language: str) -> list[str]:
    """Infer required skills from project metadata."""
    name = github_project.get("name", "").lower()
    description = github_project.get("description", "").lower()
    source = github_project.get("source", "").lower()

    text = f"{name} {description} {source}"

    skill_keywords = {
        "functions": ["function", "method", "def ", "void ", "func "],
        "arrays": ["array", "list", "vector", "collection", "[]"],
        "strings": ["string", "text", "parse", "format", "str"],
        "file_io": ["file", "json", "csv", "persist", "save", "load", "read", "write"],
        "dicts": ["dict", "map", "hash", "key-value", "dictionary"],
        "error_handling": ["error", "exception", "try", "catch", "handle", "validate"],
        "loops": ["loop", "iterate", "for ", "while ", "each"],
        "conditionals": ["if ", "else", "switch", "case", "condition", "branch"],
        "classes": ["class", "object", "struct", "record", "type"],
        "recursion": ["recursive", "recursion", "tree", "graph"],
        "algorithms": ["sort", "search", "algorithm", "optimize", "complexity"],
        "concurrency": ["thread", "async", "concurrent", "parallel", "mutex", "lock"],
        "networking": ["network", "socket", "http", "api", "client", "server"],
        "database": ["database", "sql", "orm", "query", "transaction"],
        "testing": ["test", "assert", "mock", "unit", "integration"],
    }

    skills = []
    for skill, keywords in skill_keywords.items():
        if any(kw in text for kw in keywords):
            skills.append(skill)

    # Ensure minimum skills based on language
    base_skills = {
        "python": ["functions", "arrays", "strings", "file_io"],
        "c": ["functions", "arrays", "strings", "file_io", "memory_management"],
        "java": ["functions", "arrays", "strings", "file_io", "classes"],
    }

    for skill in base_skills.get(language, []):
        if skill not in skills:
            skills.append(skill)

    return skills


def generate_grading_config(language: str, project_type: str) -> dict:
    """Generate grading configuration with weighted test suites."""
    if project_type == "capstone":
        return {
            "test_suites": [
                {"name": "unit", "path": "tests/test_core.py" if language == "python" else "tests/test_core.c" if language == "c" else "test/CoreServiceTest.java", "weight": 40},
                {"name": "integration", "path": "tests/test_integration.py" if language == "python" else "tests/test_integration.c" if language == "c" else "test/IntegrationTest.java", "weight": 25},
                {"name": "style", "checker": "ruff" if language == "python" else "clang-format" if language == "c" else "checkstyle", "weight": 15},
                {"name": "function_enforcement", "weight": 10},
                {"name": "hidden", "path": "tests/test_hidden.py" if language == "python" else "tests/test_hidden.c" if language == "c" else "test/HiddenTest.java", "weight": 10},
            ]
        }
    else:
        return {
            "test_suites": [
                {"name": "unit", "path": "tests/test_core.py" if language == "python" else "tests/test_core.c" if language == "c" else "test/CoreTest.java", "weight": 50},
                {"name": "integration", "path": "tests/test_integration.py" if language == "python" else "tests/test_integration.c" if language == "c" else "test/IntegrationTest.java", "weight": 30},
                {"name": "style", "checker": "ruff" if language == "python" else "clang-format" if language == "c" else "checkstyle", "weight": 20},
            ]
        }


def generate_progressive_hints(language: str, project_type: str, skills: list[str]) -> dict:
    """Generate progressive hints for 4 attempts."""
    if language == "python":
        return {
            "attempt_1": "Start with the data models. Define your core classes/dataclasses with validation in __post_init__ or __init__.",
            "attempt_2": "Implement the core service layer. Create the main business logic functions/methods. Use appropriate data structures.",
            "attempt_3": "Add persistence. Implement save/load functionality using JSON (Python), file I/O (C), or serialization (Java).",
            "attempt_4": "Check the test files for exact expected behavior. The main entry point should have a menu/input loop.",
        }
    elif language == "c":
        return {
            "attempt_1": "Define your structs in a header file. Include validation functions for each field.",
            "attempt_2": "Implement core functions in .c files. Use dynamic arrays or linked lists for collections.",
            "attempt_3": "Add file persistence. Use fopen/fprintf/fscanf or a JSON library like cJSON for saving/loading.",
            "attempt_4": "Review test files for exact behavior. Implement main() with a menu loop using scanf for input.",
        }
    else:  # Java
        return {
            "attempt_1": "Define your records or classes. Use Java records for immutable data or classes with validation in constructors.",
            "attempt_2": "Implement the service layer. Use ArrayList/HashMap for collections. Apply streams for filtering/transforming.",
            "attempt_3": "Add persistence. Use Jackson/Gson for JSON or java.nio for file I/O. Handle checked exceptions.",
            "attempt_4": "Check test files for exact behavior. Main class should have a menu loop with Scanner for input.",
        }


def generate_validation_hints(language: str, skills: list[str]) -> dict:
    """Generate language-specific validation hints."""
    hints = {}

    if language == "python":
        hints["python"] = "Use dataclasses for models, functions for logic, json module for persistence. Example: @dataclass class Item: name: str; items = []; json.dump([i.__dict__ for i in items], f)"
    elif language == "c":
        hints["c"] = "Define structs in headers, implement in .c files. Use dynamic arrays: Item* items = malloc(n * sizeof(Item)); Save with fprintf/fscanf or cJSON library."
    elif language == "java":
        hints["java"] = "Use records for data: record Item(String name) {}. Collections: List<Item> items = new ArrayList<>(); Persist with Gson: new Gson().toJson(items)."

    return hints


def list_sources() -> list[dict]:
    """List all configured GitHub sources."""
    return [
        {
            "name": s.name,
            "repo": s.repo,
            "path": s.path,
            "language": s.language,
            "license": s.license,
            "description": s.description,
        }
        for s in PROJECT_SOURCES
    ]


def estimate_hours(project_type: str, skill_count: int) -> int:
    """Estimate hours to complete based on project type and complexity."""
    base = 6 if project_type == "capstone" else 3
    return base + (skill_count // 3)


def list_sources() -> list[dict]:
    """List all configured GitHub sources."""
    return [
        {
            "name": s.name,
            "repo": s.repo,
            "path": s.path,
            "language": s.language,
            "license": s.license,
            "description": s.description,
        }
        for s in PROJECT_SOURCES
    ]