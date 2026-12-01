"""Offline response and bounded repair controls for a revised workplace wrapper."""

import hashlib
import json
import re


def validate_source(source, byte_limit):
    if not source.strip() or len(source.encode("utf-8")) > byte_limit:
        raise ValueError("Source is empty or above the byte limit")
    compile(source, "<candidate>", "exec", dont_inherit=True)
    return source


def decode_submission(content, finish_reason, byte_limit):
    if finish_reason == "length":
        return "output_truncated", None
    if finish_reason != "stop":
        return "incomplete_response", None
    text = content.strip()
    fence = re.fullmatch(r"```(?:python)?[ \t]*\n(.*?)\n```", text, re.DOTALL)
    try:
        return "ready", validate_source(fence[1] if fence else text, byte_limit)
    except SyntaxError:
        return "syntax_error", None
    except ValueError:
        return "invalid_source_size", None


def repair_source(original, response, *, byte_limit, changed_lines):
    """Apply one digest-bound replacement of an existing line range."""
    validate_source(original, byte_limit)
    edit = json.loads(response)
    if not isinstance(edit, dict) or set(edit) != {"base_sha256", "start_line", "end_line", "replacement"}:
        raise ValueError("Expected one line-range replacement")
    if edit["base_sha256"] != hashlib.sha256(original.encode("utf-8")).hexdigest():
        raise ValueError("Repair refers to different source")
    start, end, replacement = (edit[key] for key in ("start_line", "end_line", "replacement"))
    lines = original.splitlines(keepends=True)
    if (type(start) is not int or type(end) is not int or not 1 <= start <= end <= len(lines)
            or not isinstance(replacement, str)):
        raise ValueError("Invalid repair line range or replacement")
    if end - start + 1 > changed_lines or len(replacement.splitlines()) > changed_lines:
        raise ValueError("Repair exceeds the line limit")
    if replacement and end < len(lines) and not replacement.endswith("\n"):
        raise ValueError("Replacement must end with a newline before retained source")
    return validate_source("".join(lines[:start - 1]) + replacement + "".join(lines[end:]), byte_limit)
