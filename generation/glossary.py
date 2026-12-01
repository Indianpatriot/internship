"""Glossary for replacing outdated technical terms in generated questions and answers."""
import re

OUTDATED_TERM_REPLACEMENTS = [
    (re.compile(r"(?<!-)\bminion\s+nodes\b(?!-)", re.I), "worker nodes"),
    (re.compile(r"(?<!-)\bminion\s+node\b(?!-)", re.I), "worker node"),
    (re.compile(r"(?<!-)\bminions\b(?!-)", re.I), "worker nodes"),
    (re.compile(r"(?<!-)\bminion\b(?!-)", re.I), "worker node"),
    (re.compile(r"(?<!-)\bmaster\s+nodes\b(?!-)", re.I), "control plane nodes"),
    (re.compile(r"(?<!-)\bmaster\s+node\b(?!-)", re.I), "control plane node"),
    (re.compile(r"(?<!-)\bwhitelisted\b(?!-)", re.I), "allowlisted"),
    (re.compile(r"(?<!-)\bwhitelisting\b(?!-)", re.I), "allowlisting"),
    (re.compile(r"(?<!-)\bwhitelist\b(?!-)", re.I), "allowlist"),
    (re.compile(r"(?<!-)\bblacklisted\b(?!-)", re.I), "blocklisted"),
    (re.compile(r"(?<!-)\bblacklisting\b(?!-)", re.I), "blocklisting"),
    (re.compile(r"(?<!-)\bblacklist\b(?!-)", re.I), "blocklist"),
]

# Protect code blocks, inline code, and delimited quotes from glossary mutation
_PROTECTED_SPAN_RE = re.compile(
    r"```[\s\S]*?```|`[^`\n]+`|\"[^\"\n]+\"|(?<!\w)'[^'\n]{2,}'(?!\w)"
)

_PARENTHETICAL_DUP_RE = re.compile(
    r"\b(control plane nodes?|worker nodes?|allowlist(?:ed|ing)?|blocklist(?:ed|ing)?)"
    r"\s*\(\s*\1\s*\)",
    re.I,
)


def clean_glossary_terms(text: str) -> str:
    """Idempotently replace outdated technical terms outside code/quotes and dedupe parentheticals."""
    if not text:
        return text

    vault: dict[str, str] = {}

    def _stash(match: re.Match) -> str:
        token = f"__GLOSSARY_PROTECT_{len(vault)}__"
        vault[token] = match.group(0)
        return token

    out = _PROTECTED_SPAN_RE.sub(_stash, text)
    out = _PARENTHETICAL_DUP_RE.sub(r"\1", out)
    for pattern, repl in OUTDATED_TERM_REPLACEMENTS:
        out = pattern.sub(repl, out)
    out = _PARENTHETICAL_DUP_RE.sub(r"\1", out)

    for token, original in vault.items():
        out = out.replace(token, original)
    return out


def apply_glossary_replacements(text: str) -> str:
    """Replace outdated terminology with modern technical terms."""
    return clean_glossary_terms(text)
