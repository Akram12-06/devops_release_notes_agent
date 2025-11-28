import os

import requests
import streamlit as st
 
# You can also put this in .streamlit/secrets.toml if you like
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
 
st.set_page_config(page_title="DevOps Release Notes Generator", layout="wide")
 
st.title("🚀 DevOps Release Notes Generator")
 
st.markdown(
    """
This app uses:
 
- **Streamlit** for UI  
- **FastAPI + LangChain agent** as backend  
- **Azure OpenAI** as the LLM
 
Fill in your GitHub repo details and tag/SHA range, then generate release notes.
"""
)
 
with st.form("release_form"):
    col1, col2 = st.columns(2)
 
    with col1:
        owner = st.text_input("GitHub owner/org", placeholder="e.g. microsoft")
        repo = st.text_input("Repository name", placeholder="e.g. vscode")
 
    with col2:
        base = st.text_input("Base ref (tag/branch/SHA)", placeholder="e.g. v1.0.0")
        head = st.text_input("Head ref (tag/branch/SHA)", placeholder="e.g. v1.1.0")
 
    extra_context = st.text_area(
        "Extra context (optional)",
        help="Any deployment notes, modules to highlight, or custom instructions.",
    )
 
    submitted = st.form_submit_button("Generate Release Notes")
 
if submitted:
    if not (owner and repo and base and head):
        st.error("Please fill in owner, repo, base, and head.")
    else:
        payload = {
            "owner": owner,
            "repo": repo,
            "base": base,
            "head": head,
            "extra_context": extra_context or None,
        }
 
        with st.spinner("Talking to the release-notes agent..."):
            try:
                resp = requests.post(f"{BACKEND_URL}/generate", json=payload, timeout=120)
            except Exception as e:
                st.error(f"Request to backend failed: {e}")
            else:
                if resp.status_code != 200:
                    st.error(
                        f"Backend error {resp.status_code}:\n\n"
                        f"{resp.text}"
                    )
                else:
                    data = resp.json()
                    markdown = data.get("markdown", "")
 
                    st.subheader("📄 Generated Release Notes")
                    st.markdown(markdown, unsafe_allow_html=False)
 
                    st.divider()
                    st.download_button(
                        label="Download file",
                        data=markdown,
                        file_name="README.md",
                        mime="text/palin"
                    )
                    st.subheader("Raw Markdown")
                    st.code(markdown, language="markdown")