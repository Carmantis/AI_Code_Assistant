
from __future__ import annotations
import os
from typing import Dict, Any
import httpx
import streamlit as st

# -----------------------------
# Config & helpers
# -----------------------------
DEFAULT_API_BASE = os.getenv("API_BASE_URL", "http://localhost:8001").rstrip("/")


def get_api_base() -> str:
    """Return current API base URL from session state or default."""
    return st.session_state.get("api_base", DEFAULT_API_BASE)


def set_api_base(url: str) -> None:
    """Persist API base URL to session state (normalized)."""
    st.session_state["api_base"] = (url or DEFAULT_API_BASE).rstrip("/")


def health_check() -> Dict[str, Any]:
    """Call FastAPI /health and return a small status dict."""
    url = f"{get_api_base()}/health"
    try:
        with httpx.Client(timeout=5.0) as client:
            r = client.get(url)
            r.raise_for_status()
            return {"ok": True, "data": r.json()}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def call_analyse(code: str) -> Dict[str, Any]:
    """POST /analyse with the given code and return JSON response."""
    url = f"{get_api_base()}/analyse"
    payload = {"code": code}
    with httpx.Client(timeout=60.0) as client:
        r = client.post(url, json=payload)
        r.raise_for_status()
        return r.json()


def make_download(label: str, text: str, filename: str) -> None:
    st.download_button(label=label, data=text.encode("utf-8"), file_name=filename, mime="text/plain")


def guess_basename(code: str, default: str = "generated") -> str:
    """Guess a filename stem from the first 'def name(' occurrence."""
    import re
    m = re.search(r"^def\s+([a-zA-Z_]\w*)\s*\(", code, flags=re.MULTILINE)
    return m.group(1) if m else default


# -----------------------------
# Page config & global styles
# -----------------------------
st.set_page_config(page_title="AI Code Assistant – UI", page_icon="🤖", layout="centered")

# Centered
st.markdown(
    """
    <style>
      /* Center the main block and cap width */
      .block-container { max-width: 900px; padding-top: 2rem; }

      /* Center titles */
      .block-container h1, .block-container h2, .block-container h3 { text-align: center; }

      /* Make primary buttons full width and a bit softer */
      div.stButton > button[kind="primary"] {
        width: 100%;
        padding: 0.8rem 1rem;
        border-radius: 12px;
      }

      /* Improve text area font */
      .stTextArea textarea {
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
        min-height: 240px;
      }

      /* Card utility */
      .card {
        background: var(--background-color);
        border: 1px solid rgba(49, 51, 63, 0.15);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.03);
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# Header
# -----------------------------
st.title("🤖 AI Code Assistant")
st.caption("Paste code, analyse, and view results (commented code & unit tests).")

# -----------------------------
# Settings
# -----------------------------
with st.expander("Settings", expanded=False):
    api_input = st.text_input("API base URL", value=get_api_base(), help="FastAPI service base URL")
    if api_input != get_api_base():
        set_api_base(api_input)
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Check connection"):
            hc = health_check()
            if hc.get("ok"):
                st.success(f"API OK: {hc['data']}")
            else:
                st.error(f"Connection check failed: {hc.get('error')}")
    with col_b:
        st.write("\n")
        st.info("Use this to verify `/connection`.")

st.markdown("<div class='card'>", unsafe_allow_html=True)

# -----------------------------
# Code input + Analyse button
# -----------------------------
with st.form("analyse_form", clear_on_submit=False):
    placeholder_code = "def add(a: int, b: int) -> int:\n    return a + b"
    code_text = st.text_area(
        "Source code",
        value=st.session_state.get("last_code", placeholder_code),
        placeholder=placeholder_code,
        label_visibility="visible",
    )
    submit = st.form_submit_button("Analyse code", type="primary")

    if submit:
        if not (code_text and code_text.strip()):
            st.warning("Please paste your code first.")
        else:
            with st.spinner("Analysing code via /analyse ..."):
                try:
                    result = call_analyse(code_text)
                    st.session_state["last_result"] = result
                    st.session_state["last_code"] = code_text
                    st.success("Analysis completed.")
                except httpx.HTTPStatusError as e:
                    st.error(f"Backend error {e.response.status_code}: {e.response.text}")
                except Exception as e:
                    st.error(f"Request failed: {e}")

st.markdown("</div>", unsafe_allow_html=True)


# -----------------------------
# Results
# -----------------------------
result: Dict[str, Any] | None = st.session_state.get("last_result")
if result:
    base = guess_basename(result.get("original", st.session_state.get("last_code", "")) or "") or "generated"

    tabs = st.tabs(["Commented code", "Unit tests", "Raw JSON"])

    with tabs[0]:
        st.subheader("Commented code")
        st.code(result.get("commented", ""), language="python")
        make_download("Download commented code", result.get("commented", ""), f"{base}_commented.py")

    with tabs[1]:
        st.subheader("Unit tests (pytest)")
        st.code(result.get("test", ""), language="python")
        make_download("Download tests", result.get("test", ""), f"test_{base}.py")

    with tabs[2]:
        st.subheader("Raw JSON payload")
        st.json(result)
else:
    st.info("Paste your code above and click **Analyse code** to generate results.")

# -----------------------------
# Reset session button
# -----------------------------
with col_b:
    if st.button("Reset session"):
        st.session_state.pop("last_result", None)
        st.session_state.pop("last_code", None)
        try:
            st.cache_data.clear()
            st.cache_resource.clear()
        except Exception:
            pass
        st.success("Session reset.")
