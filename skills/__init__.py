"""Skill registry. Every .py file in this folder is loaded automatically.

To add a command, write a function and decorate it with @tool. Nothing else to change.
"""
import importlib
import pkgutil

_TOOLS = {}


def tool(description, properties=None, required=()):
    """Register a function as a tool that Claude can call."""
    def decorator(func):
        _TOOLS[func.__name__] = {
            "func": func,
            "schema": {
                "name": func.__name__,
                "description": description,
                "input_schema": {
                    "type": "object",
                    "properties": properties or {},
                    "required": list(required),
                },
            },
        }
        return func
    return decorator


def load_all():
    for module in pkgutil.iter_modules(__path__):
        importlib.import_module(f"{__name__}.{module.name}")


def schemas():
    return [t["schema"] for t in _TOOLS.values()]


def run(name, arguments):
    """Run a tool. Returns (result_text, is_error) and never raises."""
    if name not in _TOOLS:
        return f"Unknown tool: {name}", True
    try:
        return str(_TOOLS[name]["func"](**arguments)), False
    except Exception as exc:  # report the failure to Claude instead of crashing
        return f"{type(exc).__name__}: {exc}", True
