"""
Keep language documentation current by fetching from official sources.
"""
import hashlib
import html
import json
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class DocSource:
    language: str
    name: str
    url: str
    selector: str
    version_url: str | None = None


DOC_SOURCES = [
    DocSource(
        language="python",
        name="Python Tutorial",
        url="https://docs.python.org/3/tutorial/",
        selector=".document",
        version_url="https://docs.python.org/3/",
    ),
    DocSource(
        language="python",
        name="Python Library Reference",
        url="https://docs.python.org/3/library/",
        selector=".document",
    ),
    DocSource(
        language="c",
        name="C Reference - Main (cppreference)",
        url="https://en.cppreference.com/w/c/language?printable=yes",
        selector=".mw-parser-output",
        version_url="https://en.cppreference.com/w/c/versions",
    ),
    DocSource(
        language="c",
        name="C Reference - Basic Concepts",
        url="https://en.cppreference.com/w/c/language/basic_concepts?printable=yes",
        selector=".mw-parser-output",
    ),
    DocSource(
        language="c",
        name="C Reference - Statements",
        url="https://en.cppreference.com/w/c/language/statements?printable=yes",
        selector=".mw-parser-output",
    ),
    DocSource(
        language="c",
        name="C Reference - Expressions",
        url="https://en.cppreference.com/w/c/language/expressions?printable=yes",
        selector=".mw-parser-output",
    ),
    DocSource(
        language="c",
        name="C Reference - Initialization",
        url="https://en.cppreference.com/w/c/language/initialization?printable=yes",
        selector=".mw-parser-output",
    ),
    DocSource(
        language="c",
        name="C Reference - Declarations",
        url="https://en.cppreference.com/w/c/language/declarations?printable=yes",
        selector=".mw-parser-output",
    ),
    DocSource(
        language="c",
        name="C Reference - Functions",
        url="https://en.cppreference.com/w/c/language/functions?printable=yes",
        selector=".mw-parser-output",
    ),
    DocSource(
        language="c",
        name="C Reference - Pointers",
        url="https://en.cppreference.com/w/c/language/pointer?printable=yes",
        selector=".mw-parser-output",
    ),
    DocSource(
        language="c",
        name="C Reference - Arrays",
        url="https://en.cppreference.com/w/c/language/array?printable=yes",
        selector=".mw-parser-output",
    ),
    DocSource(
        language="java",
        name="Java Tutorials (Oracle)",
        url="https://docs.oracle.com/javase/tutorial/",
        selector=".main-content",
        version_url="https://docs.oracle.com/javase/17/docs/api/",
    ),
    DocSource(
        language="java",
        name="Java Language Specification",
        url="https://docs.oracle.com/javase/specs/jls/se17/html/index.html",
        selector=".main-content",
    ),
]


CACHE_DIR = Path("docs/cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def fetch_documentation(source: DocSource) -> dict[str, Any]:
    """Fetch and cache documentation from official source."""
    cache_file = CACHE_DIR / f"{source.language}_{hashlib.md5(source.url.encode()).hexdigest()}.json"

    if cache_file.exists():
        with open(cache_file, encoding='utf-8') as f:
            cached: dict[str, Any] = json.load(f)
        if time.time() - cached["fetched_at"] < 7 * 86400:
            return cached

    try:
        result = subprocess.run(
            ["curl", "-s", "-L", source.url],
            check=False,
            capture_output=True, text=True, timeout=30, encoding='utf-8', errors='replace'
        )
        if result.returncode == 0:
            content = extract_content(result.stdout, source.selector)
            # Strip BOM and other problematic characters
            content = content.replace('﻿', '')  # Remove BOM anywhere in text
            # Replace smart quotes with regular quotes
            content = content.replace('“', '"').replace('”', '"')
            content = content.replace('‘', "'").replace('’', "'")
            # Remove other problematic unicode
            content = content.replace('—', '--').replace('–', '-')
            content = content.replace('…', '...')
            data = {
                "source": source.name,
                "url": source.url,
                "language": source.language,
                "content": content,
                "fetched_at": time.time(),
                "hash": hashlib.md5(content.encode()).hexdigest(),
            }
            with open(cache_file, "w", encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return data
    except (subprocess.SubprocessError, OSError, json.JSONDecodeError) as e:
        return {"error": str(e)}

    return {"error": "Fetch failed"}


def extract_content(html_content: str, selector: str) -> str:
    """Extract content using CSS selector with beautifulsoup4 if available, fallback to regex."""
    try:
        import html as html_module

        from bs4 import BeautifulSoup
        from bs4.element import Tag
        soup = BeautifulSoup(html_content, "html.parser")

        # Handle different selector types
        elements: list[Tag] = []
        if selector.startswith("."):
            # Class selector
            elements = soup.find_all(class_=selector[1:])
        elif selector.startswith("#"):
            # ID selector
            element = soup.find(id=selector[1:])
            elements = [element] if element else []
        else:
            # Tag selector
            elements = soup.find_all(selector)

        if elements:
            # Get text from all matching elements
            texts = []
            for el in elements:
                text = el.get_text(separator="\n", strip=True)
                if text:
                    # Decode HTML entities
                    text = html_module.unescape(text)
                    texts.append(text)
            return "\n\n".join(texts)
    except ImportError:
        pass  # Fall through to regex fallback

    # Regex fallback for simple cases
    # Try to find content between body tags or common containers
    body_match = re.search(r'<body[^>]*>(.*?)</body>', html_content, re.DOTALL | re.IGNORECASE)
    if body_match:
        content = body_match.group(1)
        # Remove scripts and styles
        content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
        # Remove HTML tags
        content = re.sub(r'<[^>]+>', '\n', content)
        # Clean up whitespace
        content = re.sub(r'\n\s*\n', '\n\n', content)
        # Decode HTML entities
        import html as html_module
        content = html_module.unescape(content)
        return content.strip()[:50000]

    # Last resort: return first 50k chars
    return str(html)[:50000]


def check_documentation_currency() -> dict[str, Any]:
    """Check all doc sources for updates."""
    results = {}
    for source in DOC_SOURCES:
        current = fetch_documentation(source)
        cache_file = CACHE_DIR / f"{source.language}_{hashlib.md5(source.url.encode()).hexdigest()}.json"

        if cache_file.exists():
            with open(cache_file, encoding='utf-8') as f:
                cached = json.load(f)
            changed = current.get("hash") != cached.get("hash")
            results[source.name] = {
                "language": source.language,
                "changed": changed,
                "last_checked": time.time(),
                "current_hash": current.get("hash"),
            }
        else:
            results[source.name] = {
                "language": source.language,
                "changed": True,
                "last_checked": time.time(),
                "current_hash": current.get("hash"),
            }
    return results


def generate_reference_notes(language: str) -> str:
    """Generate updated reference notes from cached docs for a language."""
    sources = [s for s in DOC_SOURCES if s.language == language]
    if not sources:
        return f"No documentation sources configured for {language}"

    notes = [f"# {language.title()} Reference Notes\n", "*Generated from official documentation sources*\n"]

    for source in sources:
        cache_file = CACHE_DIR / f"{source.language}_{hashlib.md5(source.url.encode()).hexdigest()}.json"
        if not cache_file.exists():
            continue

        with open(cache_file, encoding='utf-8') as f:
            cached = json.load(f)

        content = cached.get("content", "")
        if not content or content.startswith("error"):
            continue

        notes.append(f"## {source.name}")
        notes.append(f"*Source: {source.url}*\n")

        # Extract key sections based on language
        if language == "python":
            sections = extract_python_sections(content)
        elif language == "c":
            sections = extract_c_sections(content)
        elif language == "java":
            sections = extract_java_sections(content)
        else:
            sections = [content[:10000]]

        for section_title, section_content in sections:
            notes.append(f"### {section_title}")
            notes.append(section_content[:5000] + ("..." if len(section_content) > 5000 else ""))
            notes.append("")

    return "\n".join(notes)


def extract_python_sections(content: str) -> list[tuple[str, str]]:
    """Extract key Python documentation sections."""
    sections = []

    # Look for common Python tutorial sections
    patterns = [
        (r"(?i)(basics?|getting started|introduction)", "Basics"),
        (r"(?i)(control flow|if|for|while|loop)", "Control Flow"),
        (r"(?i)(function|def |lambda)", "Functions"),
        (r"(?i)(data structure|list|tuple|dict|set)", "Data Structures"),
        (r"(?i)(module|import|package)", "Modules & Packages"),
        (r"(?i)(file|input|output|io|open\(|read|write)", "File I/O"),
        (r"(?i)(error|exception|try|except|raise)", "Error Handling"),
        (r"(?i)(class|object|inheritance|self)", "Classes & OOP"),
        (r"(?i)(standard library|library reference)", "Standard Library"),
    ]

    for pattern, title in patterns:
        matches = list(re.finditer(pattern, content, re.IGNORECASE))
        if matches:
            # Get content around the match
            for match in matches[:2]:  # Limit to 2 per section
                start = max(0, match.start() - 200)
                end = min(len(content), match.end() + 2000)
                section_text = content[start:end].strip()
                if len(section_text) > 100:
                    sections.append((title, section_text))

    if not sections:
        sections.append(("Overview", content[:5000]))

    return sections


def extract_c_sections(content: str) -> list[tuple[str, str]]:
    """Extract key C documentation sections."""
    sections = []

    # For individual topic pages (basic_concepts, statements, etc.), use the content directly
    # For the main page, remove navigation/sidebar content first
    if "This is a reference of the core C language constructs." in content:
        # Main page - find actual content after TOC
        nav_end = content.find("This is a reference of the core C language constructs.")
        main_content = content[nav_end:]
    else:
        # Individual topic page - use all content
        main_content = content

    # Match section headers that appear in the actual content
    patterns = [
        (r"(?i)\b(basic concepts)\b", "Basics"),
        (r"(?i)\b(keywords)\b", "Keywords"),
        (r"(?i)\b(preprocessor)\b", "Preprocessor"),
        (r"(?i)\b(statements)\b", "Statements"),
        (r"(?i)\b(expressions)\b", "Expressions"),
        (r"(?i)\b(initialization)\b", "Initialization"),
        (r"(?i)\b(declarations)\b", "Declarations"),
        (r"(?i)\b(functions)\b", "Functions"),
        (r"(?i)\b(pointers)\b", "Pointers & Arrays"),
        (r"(?i)\b(arrays)\b", "Arrays"),
        (r"(?i)\b(struct|union)\b", "Structs & Unions"),
        (r"(?i)\b(file|stdio|fopen|fprintf|fscanf)\b", "File I/O"),
        (r"(?i)\b(strings|string literals)\b", "Strings"),
    ]

    for pattern, title in patterns:
        matches = list(re.finditer(pattern, main_content, re.IGNORECASE))
        if matches:
            # For main page: take LAST match (actual section, not TOC)
            # For topic pages: take FIRST match (only match)
            match = matches[-1] if "This is a reference of the core C language constructs." in content else matches[0]
            start = match.start()
            end = min(len(main_content), match.end() + 3000)
            section_text = main_content[start:end].strip()
            if len(section_text) > 200:
                # Stop at the next major section header
                next_section = re.search(r'\n(?:Basic concepts|Keywords|Preprocessor|Statements|Expressions|Initialization|Declarations|Functions|Pointers|Arrays|Struct|Union|File|Strings|Miscellaneous|History|See also|Conformance|Inline assembly|Signal handling|Analyzability)\n', section_text[50:])
                if next_section:
                    section_text = section_text[:next_section.start()].strip()
                sections.append((title, section_text))

    if not sections:
        sections.append(("Overview", main_content[:5000]))

    return sections


def extract_java_sections(content: str) -> list[tuple[str, str]]:
    """Extract key Java documentation sections."""
    sections = []

    patterns = [
        (r"(?i)(basic|introduction|getting started|hello world)", "Basics"),
        (r"(?i)(variable|primitive|type|int|double|boolean)", "Variables & Types"),
        (r"(?i)(control|if|else|switch|for|while|loop)", "Control Flow"),
        (r"(?i)(method|function|parameter|return|void)", "Methods"),
        (r"(?i)(class|object|new |constructor|this)", "Classes & Objects"),
        (r"(?i)(inheritance|extends|super|override)", "Inheritance"),
        (r"(?i)(interface|implements|abstract)", "Interfaces"),
        (r"(?i)(exception|try|catch|throw|throws)", "Exceptions"),
        (r"(?i)(collection|arraylist|hashmap|list|set|map)", "Collections"),
        (r"(?i)(stream|lambda|functional)", "Streams & Lambdas"),
        (r"(?i)(file|io|nio|files|path)", "File I/O"),
        (r"(?i)(generic|<>|type parameter)", "Generics"),
    ]

    for pattern, title in patterns:
        matches = list(re.finditer(pattern, content, re.IGNORECASE))
        if matches:
            for match in matches[:2]:
                start = max(0, match.start() - 200)
                end = min(len(content), match.end() + 2000)
                section_text = content[start:end].strip()
                if len(section_text) > 100:
                    sections.append((title, section_text))

    if not sections:
        sections.append(("Overview", content[:5000]))

    return sections


def list_doc_sources() -> list[dict]:
    """List all configured documentation sources."""
    return [
        {
            "name": s.name,
            "language": s.language,
            "url": s.url,
            "version_url": s.version_url,
        }
        for s in DOC_SOURCES
    ]