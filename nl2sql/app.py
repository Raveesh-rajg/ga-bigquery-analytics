"""Streamlit UI for the GA NL-to-SQL agent.

Run:  GEMINI_API_KEY=... GOOGLE_APPLICATION_CREDENTIALS=/path/key.json \
      streamlit run nl2sql/app.py
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import pandas as pd
import streamlit as st

from nl2sql import run, GuardError, SCHEMA_DOC, MAX_BYTES

st.set_page_config(page_title="Ask the GA warehouse", layout="wide")
st.title("Ask the Google Analytics warehouse")
st.caption(
    f"Gemini writes BigQuery SQL against the dbt marts only; every query is "
    f"dry-run cost-checked (cap {MAX_BYTES/1e6:.0f} MB) before executing."
)

with st.expander("What can I ask? (schema)"):
    st.code(SCHEMA_DOC)

q = st.text_input(
    "Question",
    placeholder="e.g. Which channel had the best conversion rate in July 2017?",
)

if q:
    try:
        with st.spinner("generating + dry-running..."):
            result = run(q)
        st.caption(f"scanned ~{result['estimated_bytes']/1e6:.1f} MB")
        st.code(result["sql"], language="sql")
        st.dataframe(pd.DataFrame(result["rows"]), use_container_width=True)
    except GuardError as e:
        st.error(f"Blocked by guardrail: {e}")
    except Exception as e:  # surface, don't retry silently
        st.error(f"Query failed: {e}")
