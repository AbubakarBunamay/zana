#!/usr/bin/env python3
"""Report Python imports and declared dependencies without installing or importing them."""
from __future__ import annotations

import argparse
import ast
import importlib.util
import sys
from pathlib import Path

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build", "target"}
MANIFESTS = {"requirements.txt", "requirements-dev.txt", "requirements-test.txt", "pyproject.toml", "setup.cfg"}


def package_name(value: str) -> str:
    return value.split(".", 1)[0].replace("-", "_")


def local_packages(root: Path) -> set[str]:
    packages = {
        path.stem
        for path in root.rglob("*.py")
        if not any(part in SKIP for part in path.relative_to(root).parts)
    }
    packages.update(path.name for path in root.iterdir() if path.is_dir() and (path / "__init__.py").is_file())
    return packages


def imports_from(path: Path) -> set[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, UnicodeError, SyntaxError):
        return set()
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(package_name(alias.name) for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(package_name(node.module))
    return found


def discover_imports(root: Path) -> set[str]:
    found: set[str] = set()
    for path in root.rglob("*.py"):
        if any(part in SKIP for part in path.relative_to(root).parts):
            continue
        found.update(imports_from(path))
    return found


def declared_dependencies(root: Path) -> set[str]:
    found: set[str] = set()
    for path in root.iterdir():
        if path.name not in MANIFESTS or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        if path.name.startswith("requirements"):
            for line in text.splitlines():
                line = line.strip()
                if line and not line.startswith(("#", "-", ";")):
                    found.add(package_name(line.split("[", 1)[0].split("=", 1)[0].split("<", 1)[0].split(">", 1)[0].strip()))
        else:
            try:
                import tomllib
                data = tomllib.loads(text) if path.suffix == ".toml" else {}
            except (ModuleNotFoundError, ValueError):
                data = {}
            project = data.get("project", {}) if isinstance(data, dict) else {}
            for dependency in project.get("dependencies", []) if isinstance(project, dict) else []:
                found.add(package_name(str(dependency).split("[", 1)[0].strip()))
            optional = project.get("optional-dependencies", {}) if isinstance(project, dict) else {}
            if isinstance(optional, dict):
                for values in optional.values():
                    for dependency in values if isinstance(values, list) else []:
                        found.add(package_name(str(dependency).split("[", 1)[0].strip()))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".")
    args = parser.parse_args()
    root = Path(args.path).expanduser().resolve()
    if not root.is_dir():
        parser.error(f"not a directory: {root}")
    imported = discover_imports(root)
    local = local_packages(root)
    stdlib = set(getattr(sys, "stdlib_module_names", ()))
    standard = sorted(imported & stdlib)
    external = sorted(imported - stdlib - local)
    declared = declared_dependencies(root)
    missing_declared = sorted(set(external) - declared)
    unused_declared = sorted(declared - set(external))
    print(f"Project: {root}\nPython imports: {len(imported)} unique top-level package(s)")
    print("\nStandard library:\n  " + (", ".join(standard) or "(none)"))
    print("\nLocal modules:\n  " + (", ".join(sorted(imported & local)) or "(none)"))
    print("\nExternal imports:")
    if external:
        for name in external:
            available = "available" if importlib.util.find_spec(name) else "not found"
            print(f"  {name} ({available})")
    else:
        print("  (none)")
    print("\nDeclared dependencies:\n  " + (", ".join(sorted(declared)) or "(none detected)"))
    print("\nExternal imports not declared:\n  " + (", ".join(missing_declared) or "(none detected)"))
    if unused_declared:
        print("\nDeclared packages not observed in imports (may be indirect or optional):\n  " + ", ".join(unused_declared))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
