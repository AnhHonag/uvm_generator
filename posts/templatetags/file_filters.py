from django import template
import os

register = template.Library()

@register.filter
def file_language(filename):
    ext = os.path.splitext(filename)[1].lower()

    return {
        ".py": "language-python",
        ".json": "language-json",
        ".html": "language-xml",
        ".xml": "language-xml",
        ".sv": "language-verilog",
        ".svh": "language-verilog",
        ".v": "language-verilog",
        ".js": "language-javascript",
        ".css": "language-css",
    }.get(ext, "")
