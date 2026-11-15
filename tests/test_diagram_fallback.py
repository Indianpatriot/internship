"""Tests for diagram text fallback in marking schemes.

Validates:
1. Usable vs unreadable/missing/unavailable figure detection.
2. Context sufficiency detection.
3. Fallback generation with each supported provider (ollama, openai, gemini, mock).
4. Safe handling of missing credentials and provider errors (timeouts, HTTP 401/500).
5. Groundedness (does not claim to describe missing images, does not invent facts).
6. Non-interruption guarantee (never fails question generation or paper export).
7. Inclusion in DOCX and PDF document exports when figures are missing or unreadable.
8. Preservation of normal image behavior when a usable figure exists.
9. Respecting the include_figures=False option.
"""
import io
import os
import tempfile
from unittest.mock import MagicMock, patch
import docx
import fitz
import pytest
import requests

import config
from generation.diagram_fallback import (
    FALLBACK_SYSTEM_PROMPT,
    attach_diagram_fallbacks_to_scheme,
    generate_diagram_fallback,
    get_default_hand_drawn_guidance,
    get_usable_figures,
    is_context_sufficient,
    is_figure_usable,
    mask_credential,
    resolve_diagram_guidance,
)
from generation.mock_client import MockClient
from export_utils import create_docx_exam_paper, create_pdf_exam_paper


@pytest.fixture
def valid_png_path(tmp_path):
    """Create a temporary valid PNG image."""
    img_p = str(tmp_path / "valid_test.png")
    pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 100, 100), 0)
    pix.clear_with(0x40)
    pix.save(img_p)
    return img_p


@pytest.fixture
def corrupt_png_path(tmp_path):
    """Create a temporary corrupted/unreadable image file."""
    img_p = str(tmp_path / "corrupt_test.png")
    with open(img_p, "wb") as f:
        f.write(b"NOT_A_VALID_IMAGE_DATA_CORRUPTED_BYTES")
    return img_p


@pytest.fixture
def empty_png_path(tmp_path):
    """Create a temporary 0-byte image file."""
    img_p = str(tmp_path / "empty_test.png")
    with open(img_p, "wb") as f:
        pass
    return img_p


# =============================================================================
# 1. Figure Usability & Extraction Verification Tests
# =============================================================================

def test_is_figure_usable_with_valid_image(valid_png_path):
    fig = {"figure_id": "f1", "image_path": valid_png_path}
    assert is_figure_usable(fig) is True
    assert len(get_usable_figures([fig])) == 1


def test_is_figure_usable_with_missing_unreadable_and_empty_images(
    corrupt_png_path, empty_png_path, tmp_path
):
    non_existent_p = str(tmp_path / "does_not_exist.png")

    assert is_figure_usable({"image_path": non_existent_p}) is False
    assert is_figure_usable({"image_path": corrupt_png_path}) is False
    assert is_figure_usable({"image_path": empty_png_path}) is False
    assert is_figure_usable(None) is False
    assert is_figure_usable({}) is False
    assert is_figure_usable({"image_path": ""}) is False

    figs = [
        {"image_path": corrupt_png_path},
        {"image_path": empty_png_path},
        {"image_path": non_existent_p},
    ]
    assert get_usable_figures(figs) == []


# =============================================================================
# 2. Context Sufficiency & Hand-Drawn Baseline Guidance Tests
# =============================================================================

def test_is_context_sufficient_behavior():
    # Empty or whitespace only
    assert is_context_sufficient("", "", "", "") is False
    assert is_context_sufficient(None, None, None, None) is False
    assert is_context_sufficient("   ", " \n\t ", "", "") is False
    # Insufficient words (< 5 words)
    assert is_context_sufficient("draw it", "", "", "") is False

    # Sufficient context
    assert is_context_sufficient(
        question="Explain Docker architecture with a diagram?",
        expected="Client, daemon, and container runtime components",
        criterion="Architecture Diagram",
        textbook_text="Docker decouples applications using container virtualization.",
    ) is True


def test_get_default_hand_drawn_guidance():
    text = get_default_hand_drawn_guidance("Client, Daemon, and Registry")
    assert "No figure available in the textbook for this topic" in text
    assert "Client, Daemon, and Registry" in text

    # When expected is None, uses reasonable default
    fallback_default = get_default_hand_drawn_guidance(None)
    assert "No figure available in the textbook for this topic" in fallback_default
    assert "key architectural components" in fallback_default


def test_credential_masking():
    assert mask_credential(None) == "<not-set>"
    assert mask_credential("") == "<not-set>"
    assert mask_credential("12345") == "***"
    masked = mask_credential("sk-abcdef123456789xyz")
    assert masked.startswith("sk-")
    assert masked.endswith("xyz")
    assert "123456" not in masked


# =============================================================================
# 3. Provider Generation Tests (Ollama, OpenAI, Gemini, Mock)
# =============================================================================

def test_fallback_generation_mock_provider():
    res = generate_diagram_fallback(
        question="Illustrate the lifecycle of an OS process with a diagram?",
        expected="Ready, Running, Blocked, Terminated states and transitions",
        provider="mock",
    )
    assert "Hand-drawn diagram" in res or "states" in res.lower()
    assert "Ready, Running, Blocked, Terminated" in res
    # Must not claim to describe missing textbook picture
    assert "missing photograph" not in res.lower()
    assert "the textbook shows" not in res.lower()


def test_fallback_generation_with_injected_mock_client():
    client = MockClient()
    res = generate_diagram_fallback(
        question="Draw the MVC architecture pattern?",
        expected="Model, View, Controller interactions",
        client=client,
    )
    assert "Model, View, Controller" in res


def test_fallback_generation_ollama_provider():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "response": (
            "Hand-drawn diagram specifications:\n"
            "- Draw Model block representing business data and state logic\n"
            "- Draw View block showing UI representation\n"
            "- Draw Controller block processing user input and routing updates"
        )
    }

    with patch("requests.post", return_value=mock_resp) as mock_post:
        res = generate_diagram_fallback(
            question="Draw MVC architecture?",
            criterion="Architecture Diagram",
            expected="Model, View, and Controller blocks",
            provider="ollama",
            endpoint="http://localhost:11434",
            model="llama3.1:8b",
        )
        assert "Model block" in res
        assert "Controller block" in res
        mock_post.assert_called_once()
        call_url = mock_post.call_args[0][0]
        assert call_url == "http://localhost:11434/api/generate"


def test_fallback_generation_openai_provider():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": (
                        "Diagram Guidance:\n"
                        "1. Student should draw Docker Client sending REST API requests.\n"
                        "2. Central Docker Daemon managing containers and images.\n"
                        "3. Registry storing public/private images."
                    )
                }
            }
        ]
    }

    with patch("requests.post", return_value=mock_resp) as mock_post:
        res = generate_diagram_fallback(
            question="Explain Docker architecture with a diagram?",
            criterion="Architecture Diagram",
            expected="Client, daemon, registry",
            provider="openai",
            endpoint="https://api.openai.com/v1",
            model="gpt-4o-mini",
            api_key="test-sk-key-12345",
        )
        assert "Docker Client" in res
        assert "Docker Daemon" in res
        mock_post.assert_called_once()
        headers = mock_post.call_args[1]["headers"]
        assert headers["Authorization"] == "Bearer test-sk-key-12345"


def test_fallback_generation_gemini_provider():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "candidates": [
            {
                "content": {
                    "parts": [
                        {
                            "text": (
                                "Hand-drawn requirements:\n"
                                "- Illustrate TCP 3-way handshake with SYN, SYN-ACK, and ACK arrows.\n"
                                "- Clearly label sequence numbers."
                            )
                        }
                    ]
                }
            }
        ]
    }

    with patch("requests.post", return_value=mock_resp) as mock_post:
        res = generate_diagram_fallback(
            question="Illustrate TCP handshake with a sequence diagram?",
            criterion="Sequence Diagram",
            expected="SYN, SYN-ACK, ACK packets with sequence numbers",
            provider="gemini",
            endpoint="https://generativelanguage.googleapis.com/v1beta",
            model="gemini-1.5-flash",
            api_key="test-gemini-key-98765",
        )
        assert "TCP 3-way handshake" in res
        mock_post.assert_called_once()
        url = mock_post.call_args[0][0]
        assert "key=test-gemini-key-98765" in url


# =============================================================================
# 4. Error Handling & Missing Credentials Tests
# =============================================================================

def test_missing_credentials_returns_default_guidance():
    # OpenAI without API key
    with patch.dict(os.environ, {"OPENAI_API_KEY": "", "DIAGRAM_FALLBACK_API_KEY": ""}):
        res = generate_diagram_fallback(
            question="Explain TCP with diagram?",
            expected="TCP packets",
            provider="openai",
            api_key="",
        )
        assert "No figure available in the textbook" in res
        assert "TCP packets" in res

    # Gemini without API key
    with patch.dict(os.environ, {"GEMINI_API_KEY": "", "DIAGRAM_FALLBACK_API_KEY": ""}):
        res_gemini = generate_diagram_fallback(
            question="Explain TCP with diagram?",
            expected="TCP packets",
            provider="gemini",
            api_key="",
        )
        assert "No figure available in the textbook" in res_gemini
        assert "TCP packets" in res_gemini


def test_provider_http_errors_return_default_guidance():
    # 401 Unauthorized
    mock_err_401 = MagicMock()
    mock_err_401.status_code = 401
    mock_err_401.raise_for_status.side_effect = requests.HTTPError("401 Unauthorized")

    with patch("requests.post", return_value=mock_err_401):
        res = generate_diagram_fallback(
            question="Explain Docker architecture?",
            expected="Client and daemon",
            provider="openai",
            api_key="invalid-key",
        )
        assert "No figure available in the textbook" in res

    # 500 Server Error
    mock_err_500 = MagicMock()
    mock_err_500.status_code = 500
    mock_err_500.raise_for_status.side_effect = requests.HTTPError("500 Internal Server Error")

    with patch("requests.post", return_value=mock_err_500):
        res_500 = generate_diagram_fallback(
            question="Explain Docker architecture?",
            expected="Client and daemon",
            provider="ollama",
        )
        assert "No figure available in the textbook" in res_500

    # Network Connection Timeout
    with patch("requests.post", side_effect=requests.exceptions.Timeout("Connection timed out")):
        res_timeout = generate_diagram_fallback(
            question="Explain Docker architecture?",
            expected="Client and daemon",
            provider="ollama",
        )
        assert "No figure available in the textbook" in res_timeout


def test_mock_client_failure_mode_returns_default_guidance():
    client_timeout = MockClient(fail_mode="timeout")
    res = generate_diagram_fallback(
        question="Draw MVC architecture?",
        expected="Model, View, Controller",
        client=client_timeout,
    )
    assert "No figure available in the textbook" in res
    assert "Model, View, Controller" in res


def test_insufficient_context_returns_default_guidance():
    # When context is blank, does not invoke network
    with patch("requests.post") as mock_post:
        res = generate_diagram_fallback(
            question="",
            criterion="",
            expected="",
            textbook_text="",
            provider="ollama",
        )
        mock_post.assert_not_called()
        assert "No figure available in the textbook" in res


# =============================================================================
# 5. Scheme Attachment & Guidance Resolution Tests
# =============================================================================

def test_attach_diagram_fallbacks_to_scheme_attaches_only_when_no_usable_figure(valid_png_path):
    scheme = {
        "total_marks": 10,
        "criteria": [
            {"no": 1, "criterion": "Definition", "marks": 2, "kind": "definition", "expected": "Text"},
            {
                "no": 2,
                "criterion": "Diagram without figure",
                "marks": 4,
                "kind": "diagram",
                "expected": "Key pipeline components",
            },
            {
                "no": 3,
                "criterion": "Diagram with valid figure",
                "marks": 4,
                "kind": "diagram",
                "expected": "Extracted architectural diagram",
                "figures": [{"figure_id": "f_ok", "image_path": valid_png_path}],
            },
        ],
    }

    q = {"question": "Explain CI/CD pipeline architecture with a diagram?"}
    attach_diagram_fallbacks_to_scheme(scheme, question_record=q, provider="mock")

    # Criterion 1 (definition) untouched
    assert "diagram_fallback" not in scheme["criteria"][0]

    # Criterion 2 (diagram without figure) got fallback attached
    assert "diagram_fallback" in scheme["criteria"][1]
    assert "pipeline components" in scheme["criteria"][1]["diagram_fallback"]

    # Criterion 3 (diagram with valid figure) untouched because figure is usable
    assert "diagram_fallback" not in scheme["criteria"][2]


# =============================================================================
# 6. Document Export Integration Tests (DOCX and PDF)
# =============================================================================

def test_export_includes_fallback_when_figure_unavailable():
    questions = [
        {
            "id": "1",
            "question": "Illustrate microservice decomposition with a diagram?",
            "marks": 5,
            "level": "L3",
            "co": "CO2",
            "answer": "Microservices decompose monolithic applications into independent services.",
            "marking_scheme": {
                "total_marks": 5,
                "criteria": [
                    {
                        "no": 1,
                        "criterion": "Microservice Diagram",
                        "expected": "API Gateway, Service A, Service B, Database per service",
                        "marks": 5,
                        "kind": "diagram",
                        "diagram_fallback": "Hand-drawn specifications: Student must draw API Gateway routing requests to Service A and Service B with isolated datastores.",
                    }
                ],
            },
        }
    ]

    # 1. DOCX Export
    docx_bytes = create_docx_exam_paper(questions, include_figures=True)
    assert len(docx_bytes) > 1000

    import docx
    doc = docx.Document(io.BytesIO(docx_bytes))
    full_text = "\n".join(p.text for p in doc.paragraphs)
    assert "Diagram Guidance:" in full_text
    assert "API Gateway" in full_text
    assert "Service A" in full_text

    # 2. PDF Export
    pdf_bytes = create_pdf_exam_paper(questions, include_figures=True)
    assert len(pdf_bytes) > 1000

    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pdf_text = "\n".join(page.get_text() for page in pdf_doc)
    pdf_doc.close()
    assert "Diagram Guidance:" in pdf_text
    assert "API Gateway" in pdf_text


def test_export_includes_fallback_when_figure_is_corrupt(corrupt_png_path):
    questions = [
        {
            "id": "1",
            "question": "Draw the event-driven architecture?",
            "marks": 5,
            "level": "L3",
            "co": "CO2",
            "answer": "Event-driven architecture decouples producers from consumers using message brokers.",
            "marking_scheme": {
                "total_marks": 5,
                "criteria": [
                    {
                        "no": 1,
                        "criterion": "Event Broker Diagram",
                        "expected": "Event Producer, Event Broker, Event Consumer",
                        "marks": 5,
                        "kind": "diagram",
                        "figures": [
                            {
                                "figure_id": "fig_bad",
                                "image_path": corrupt_png_path,
                                "caption": "Unreadable Broker Diagram",
                            }
                        ],
                        "diagram_fallback": "Hand-drawn requirements: Student must illustrate Event Producer, Event Broker, and Event Consumer.",
                    }
                ],
            },
        }
    ]

    # Because image is corrupt, export must not crash and must render text fallback
    docx_bytes = create_docx_exam_paper(questions, include_figures=True)
    doc = docx.Document(io.BytesIO(docx_bytes))
    full_docx_text = "\n".join(p.text for p in doc.paragraphs)
    assert "Diagram Guidance:" in full_docx_text
    assert "Event Producer" in full_docx_text

    pdf_bytes = create_pdf_exam_paper(questions, include_figures=True)
    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pdf_text = "\n".join(page.get_text() for page in pdf_doc)
    pdf_doc.close()
    assert "Diagram Guidance:" in pdf_text
    assert "Event Producer" in pdf_text


def test_export_preserves_image_when_figure_usable(valid_png_path):
    questions = [
        {
            "id": "1",
            "question": "Explain Docker architecture with a diagram?",
            "marks": 5,
            "level": "L2",
            "co": "CO1",
            "answer": "Docker uses a client-server architecture.",
            "marking_scheme": {
                "total_marks": 5,
                "criteria": [
                    {
                        "no": 1,
                        "criterion": "Architecture Diagram",
                        "expected": "Daemon, client, container runtime",
                        "marks": 5,
                        "kind": "diagram",
                        "figures": [
                            {
                                "figure_id": "fig_valid",
                                "image_path": valid_png_path,
                                "caption": "Figure 1.1 Docker Architecture",
                                "book_title": "Docker In Action",
                                "page": 42,
                            }
                        ],
                    }
                ],
            },
        }
    ]

    docx_bytes = create_docx_exam_paper(questions, include_figures=True)
    doc = docx.Document(io.BytesIO(docx_bytes))
    full_docx = "\n".join(p.text for p in doc.paragraphs)
    assert "Figure 1.1 Docker Architecture" in full_docx
    # When figure is usable, fallback is NOT rendered
    assert "Diagram Guidance: No figure available" not in full_docx

    pdf_bytes = create_pdf_exam_paper(questions, include_figures=True)
    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pdf_text = "\n".join(page.get_text() for page in pdf_doc)
    pdf_doc.close()
    assert "Figure 1.1 Docker Architecture" in pdf_text
    assert "Diagram Guidance: No figure available" not in pdf_text


def test_export_respects_include_figures_false(valid_png_path):
    questions = [
        {
            "id": "1",
            "question": "Explain Docker architecture with a diagram?",
            "marks": 5,
            "level": "L2",
            "co": "CO1",
            "answer": "Docker uses a client-server architecture.",
            "marking_scheme": {
                "total_marks": 5,
                "criteria": [
                    {
                        "no": 1,
                        "criterion": "Architecture Diagram",
                        "expected": "Daemon, client, container runtime",
                        "marks": 5,
                        "kind": "diagram",
                        "figures": [
                            {
                                "figure_id": "fig_valid",
                                "image_path": valid_png_path,
                                "caption": "Figure 1.1 Docker Architecture",
                            }
                        ],
                        "diagram_fallback": "Hand-drawn guidance here",
                    }
                ],
            },
        }
    ]

    # When include_figures is False, neither the image nor the diagram guidance is output
    docx_bytes = create_docx_exam_paper(questions, include_figures=False)
    doc = docx.Document(io.BytesIO(docx_bytes))
    full_docx = "\n".join(p.text for p in doc.paragraphs)
    assert "Figure 1.1 Docker Architecture" not in full_docx
    assert "Diagram Guidance" not in full_docx

    pdf_bytes = create_pdf_exam_paper(questions, include_figures=False)
    pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pdf_text = "\n".join(page.get_text() for page in pdf_doc)
    pdf_doc.close()
    assert "Figure 1.1 Docker Architecture" not in pdf_text
    assert "Diagram Guidance" not in pdf_text
