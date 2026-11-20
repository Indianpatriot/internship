"""Diagram fallback module for marking schemes.

Generates concise, grounded text alternatives for diagram-related marking schemes
when textbook figures cannot be extracted, are unreadable, or are unavailable.
Supports multiple LLM providers (Ollama, OpenAI-compatible APIs, Gemini, and Mock),
with strict fallback to default hand-drawn diagram guidance upon any failure or
insufficient context, ensuring question generation and document export are never interrupted.
"""
import logging
import os
import re
from typing import Any, Optional

import fitz  # PyMuPDF
import requests

import config

logger = logging.getLogger("exam_generator")

FALLBACK_SYSTEM_PROMPT = """You are an academic exam evaluation assistant.
A question requires a diagram, but no textbook figure is available.
Based ONLY on the provided context below, generate either:
1. Clear guidance on what a student should include in a hand-drawn diagram (key components and labels), OR
2. A brief, concise explanation of the core concept being illustrated.

STRICT INSTRUCTIONS:
- Use ONLY facts and components provided in the context. Do NOT invent facts or external details.
- Do NOT claim or imply that this text describes the missing textbook image.
- Keep the output concise, direct, and useful for examiners grading the question.
- Do NOT include any preamble, conversational filler, or meta comments."""


def mask_credential(key: Optional[str]) -> str:
    """Mask an API key for safe logging without exposing secrets."""
    if not key:
        return "<not-set>"
    k = str(key).strip()
    if len(k) <= 6:
        return "***"
    return f"{k[:3]}...{k[-3:]}"


def is_figure_usable(figure: Optional[dict[str, Any]]) -> bool:
    """Check if a figure record points to an existing, non-empty, and readable image file."""
    if not figure or not isinstance(figure, dict):
        return False
    img_path = figure.get("image_path")
    if not img_path or not isinstance(img_path, str):
        return False
    if not os.path.exists(img_path) or not os.path.isfile(img_path):
        return False
    try:
        if os.path.getsize(img_path) <= 0:
            return False
        pix = fitz.Pixmap(img_path)
        ok = pix.width > 0 and pix.height > 0
        pix = None
        return ok
    except Exception:
        return False


def get_usable_figures(figures: Optional[list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Filter a list of figures to only those that are usable."""
    if not figures or not isinstance(figures, list):
        return []
    return [f for f in figures if is_figure_usable(f)]


def get_default_hand_drawn_guidance(expected: Optional[str] = None) -> str:
    """Return the baseline hand-drawn diagram guidance."""
    exp = (expected or "").strip() or "key architectural components"
    return f"No figure available in the textbook for this topic. Expected: hand-drawn diagram showing: {exp}"


def is_context_sufficient(
    question: Optional[str] = None,
    expected: Optional[str] = None,
    criterion: Optional[str] = None,
    textbook_text: Optional[str] = None,
) -> bool:
    """Determine whether enough context exists to generate a meaningful, grounded fallback.

    Requires at least one substantive field with minimum informational words.
    """
    combined = f"{question or ''} {expected or ''} {criterion or ''} {textbook_text or ''}".strip()
    words = re.findall(r"\b[a-zA-Z0-9_\-]{2,}\b", combined)
    return len(words) >= 5


def build_fallback_prompt(
    question: Optional[str] = None,
    criterion: Optional[str] = None,
    expected: Optional[str] = None,
    textbook_text: Optional[str] = None,
) -> str:
    """Assemble the user prompt for the fallback generation request."""
    parts = []
    if question and question.strip():
        parts.append(f"Question: {question.strip()}")
    if criterion and criterion.strip():
        parts.append(f"Marking Criterion: {criterion.strip()}")
    if expected and expected.strip():
        parts.append(f"Expected Diagram Elements: {expected.strip()}")
    if textbook_text and textbook_text.strip():
        words = textbook_text.strip().split()
        snippet = " ".join(words[:250]) + ("..." if len(words) > 250 else "")
        parts.append(f"Relevant Textbook Excerpt: {snippet}")

    context_block = "\n".join(parts)
    return (
        f"{context_block}\n\n"
        "Generate concise diagram guidance (key components/labels for a hand-drawn diagram or brief concept explanation):"
    )


def _call_ollama(
    prompt: str,
    endpoint: str,
    model: str,
    timeout: int,
    client: Optional[Any] = None,
) -> str:
    """Call Ollama endpoint or client for fallback generation."""
    if client is not None and hasattr(client, "generate"):
        return client.generate(prompt=prompt, num_predict=160, temperature=0.2)

    url = f"{endpoint.rstrip('/')}/api/generate"
    payload = {
        "model": model,
        "prompt": f"{FALLBACK_SYSTEM_PROMPT}\n\n{prompt}",
        "stream": False,
        "options": {
            "temperature": 0.2,
            "num_predict": 160,
        },
    }
    resp = requests.post(url, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    return data.get("response", "").strip()


def _call_openai(
    prompt: str,
    endpoint: str,
    model: str,
    api_key: str,
    timeout: int,
) -> str:
    """Call OpenAI-compatible chat completion endpoint."""
    if not api_key:
        raise ValueError("Missing API key for OpenAI-compatible provider")

    url = f"{endpoint.rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": FALLBACK_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 160,
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    choices = data.get("choices", [])
    if choices and isinstance(choices, list):
        msg = choices[0].get("message", {})
        return msg.get("content", "").strip()
    return ""


def _call_gemini(
    prompt: str,
    endpoint: str,
    model: str,
    api_key: str,
    timeout: int,
) -> str:
    """Call Google Gemini generateContent endpoint."""
    if not api_key:
        raise ValueError("Missing API key for Gemini provider")

    url = f"{endpoint.rstrip('/')}/models/{model}:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [
            {
                "parts": [{"text": f"{FALLBACK_SYSTEM_PROMPT}\n\n{prompt}"}]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 160,
        },
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    candidates = data.get("candidates", [])
    if candidates and isinstance(candidates, list):
        parts = candidates[0].get("content", {}).get("parts", [])
        if parts:
            return parts[0].get("text", "").strip()
    return ""


def _call_mock(
    question: Optional[str],
    expected: Optional[str],
    textbook_text: Optional[str],
) -> str:
    """Generate deterministic mock fallback based on available context."""
    elements = (expected or "").strip() or "key components and structural boundaries"
    return (
        f"Hand-drawn diagram specifications: Clearly illustrate {elements}. "
        "Include labels for each functional block and directional arrows indicating data or control flow."
    )


def generate_diagram_fallback(
    question: Optional[str] = None,
    criterion: Optional[str] = None,
    expected: Optional[str] = None,
    textbook_text: Optional[str] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
    endpoint: Optional[str] = None,
    api_key: Optional[str] = None,
    timeout: Optional[int] = None,
    client: Optional[Any] = None,
) -> str:
    """Generate a concise, grounded diagram text fallback or default hand-drawn guidance.

    Never raises exceptions: returns default guidance on any error or insufficiency.
    """
    default_guidance = get_default_hand_drawn_guidance(expected)

    # 1. Check context sufficiency
    if not is_context_sufficient(question, expected, criterion, textbook_text):
        logger.debug("Insufficient context for diagram fallback; returning default guidance.")
        return default_guidance

    # 2. Resolve provider and configuration
    prov = (provider or getattr(config, "DIAGRAM_FALLBACK_PROVIDER", "ollama") or "ollama").lower().strip()
    to = timeout or getattr(config, "DIAGRAM_FALLBACK_TIMEOUT", 15)

    # Allow injected MockClient or mock provider
    if prov == "mock" or (client is not None and getattr(client, "__class__", None).__name__ == "MockClient"):
        try:
            if client is not None and hasattr(client, "generate"):
                p = build_fallback_prompt(question, criterion, expected, textbook_text)
                out = client.generate(p)
                if out and out.strip():
                    return out.strip()
            return _call_mock(question, expected, textbook_text)
        except Exception as ex:
            logger.warning("Mock diagram fallback error: %s; returning default guidance", ex)
            return default_guidance

    prompt = build_fallback_prompt(question, criterion, expected, textbook_text)

    try:
        if prov == "ollama":
            ep = endpoint or getattr(config, "DIAGRAM_FALLBACK_ENDPOINT", "") or getattr(config, "OLLAMA_HOST", "http://localhost:11434")
            m = model or getattr(config, "DIAGRAM_FALLBACK_MODEL", "") or getattr(config, "OLLAMA_MODEL", "llama3.1:8b")
            result = _call_ollama(prompt, ep, m, to, client=client)
        elif prov in ("openai", "azure_openai", "vllm"):
            ep = endpoint or getattr(config, "DIAGRAM_FALLBACK_ENDPOINT", "") or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
            m = model or getattr(config, "DIAGRAM_FALLBACK_MODEL", "") or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
            k = api_key or getattr(config, "DIAGRAM_FALLBACK_API_KEY", "") or os.getenv("OPENAI_API_KEY", "")
            result = _call_openai(prompt, ep, m, k, to)
        elif prov in ("gemini", "google"):
            ep = endpoint or getattr(config, "DIAGRAM_FALLBACK_ENDPOINT", "") or os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta")
            m = model or getattr(config, "DIAGRAM_FALLBACK_MODEL", "") or os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
            k = api_key or getattr(config, "DIAGRAM_FALLBACK_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")
            result = _call_gemini(prompt, ep, m, k, to)
        else:
            logger.warning("Unsupported diagram fallback provider '%s'; using default guidance", prov)
            return default_guidance

        cleaned = (result or "").strip()
        # Clean any unwanted markdown fences if returned
        cleaned = re.sub(r"^```(?:markdown|text)?\s*", "", cleaned, flags=re.I)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        cleaned = cleaned.strip()

        if cleaned and len(cleaned.split()) >= 3:
            return cleaned
        return default_guidance
    except Exception as ex:
        logger.warning(
            "Diagram fallback generation failed with provider '%s' (%s); returning default guidance",
            prov,
            ex,
        )
        return default_guidance


def resolve_diagram_guidance(
    criterion: Optional[dict[str, Any]] = None,
    scheme: Optional[dict[str, Any]] = None,
    question_record: Optional[dict[str, Any]] = None,
    chunk_text: Optional[str] = None,
    provider: Optional[str] = None,
    client: Optional[Any] = None,
) -> str:
    """Resolve or generate the text fallback for a diagram criterion.

    Prioritizes pre-generated fallback stored on the criterion or scheme.
    If none exists, safely generates one using available context or returns
    the default hand-drawn diagram guidance. Never raises an exception.
    """
    try:
        # Check if pre-attached on criterion
        if criterion and isinstance(criterion, dict):
            pre = criterion.get("diagram_fallback")
            if pre and str(pre).strip():
                return str(pre).strip()

        # Check if pre-attached on scheme
        if scheme and isinstance(scheme, dict):
            pre = scheme.get("diagram_fallback")
            if pre and str(pre).strip():
                return str(pre).strip()

        # Extract context
        q_text = question_record.get("question") if question_record else ""
        crit_name = criterion.get("criterion") if criterion else ""
        expected = criterion.get("expected") if criterion else ""
        txt = chunk_text or (question_record.get("answer") if question_record else "")

        return generate_diagram_fallback(
            question=q_text,
            criterion=crit_name,
            expected=expected,
            textbook_text=txt,
            provider=provider,
            client=client,
        )
    except Exception as ex:
        logger.warning("Error resolving diagram guidance: %s; using default guidance", ex)
        exp = criterion.get("expected") if criterion else None
        return get_default_hand_drawn_guidance(exp)


def attach_diagram_fallbacks_to_scheme(
    scheme: dict[str, Any],
    question_record: Optional[dict[str, Any]] = None,
    chunk_text: Optional[str] = None,
    provider: Optional[str] = None,
    client: Optional[Any] = None,
) -> None:
    """Attach generated diagram fallback text to diagram criteria lacking usable figures."""
    if not scheme or not isinstance(scheme, dict):
        return

    criteria = scheme.get("criteria", [])
    if not isinstance(criteria, list):
        return

    q_text = question_record.get("question") if question_record else ""
    txt = chunk_text or (question_record.get("answer") if question_record else "")

    for crit in criteria:
        if not isinstance(crit, dict) or crit.get("kind") != "diagram":
            continue

        figs = crit.get("figures", [])
        usable = get_usable_figures(figs)

        # Also check scheme reference_figures
        if not usable and scheme.get("reference_figures"):
            usable = get_usable_figures(scheme.get("reference_figures", []))

        if not usable:
            # Figure is missing, unreadable, or unavailable: generate fallback
            fallback = generate_diagram_fallback(
                question=q_text,
                criterion=crit.get("criterion"),
                expected=crit.get("expected"),
                textbook_text=txt,
                provider=provider,
                client=client,
            )
            crit["diagram_fallback"] = fallback
            scheme["diagram_fallback"] = fallback

