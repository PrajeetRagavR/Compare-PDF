import streamlit as st
import requests
import os

st.set_page_config(layout="wide")
st.title("PDF Comparison Tool")

# FastAPI endpoint
FASTAPI_URL = os.getenv("FASTAPI_URL", "http://localhost:8000")
COMPARE_ENDPOINT = f"{FASTAPI_URL}/compare-pdfs/"

with st.sidebar:
    st.header("Upload PDFs")
    pdf_file1 = st.file_uploader("Upload first PDF", type=["pdf"], key="pdf1")
    pdf_file2 = st.file_uploader("Upload second PDF", type=["pdf"], key="pdf2")
    enable_ocr = st.checkbox("Enable OCR for text extraction", value=False)
    no_semantic = st.checkbox("Disable Semantic Comparison", value=False)

    compare_button = st.button("Compare PDFs")

if compare_button and pdf_file1 and pdf_file2:
    st.info("Comparing PDFs... This may take a moment.")
    files = {
        "pdf1": (pdf_file1.name, pdf_file1.getvalue(), "application/pdf"),
        "pdf2": (pdf_file2.name, pdf_file2.getvalue(), "application/pdf"),
    }
    data = {
        "enable_ocr": enable_ocr,
        "no_semantic": no_semantic
    }

    try:
        response = requests.post(COMPARE_ENDPOINT, files=files, data=data)
        if response.status_code == 200:
            result = response.json()
            st.success("Comparison complete!")
            st.subheader("Comparison Summary")
            st.write(result.get("summary", "No summary available."))

            html_report_url = f"{FASTAPI_URL}{result.get('html_report')}"
            pdf_report_url = f"{FASTAPI_URL}{result.get('pdf_report')}"

            st.markdown(f"[View HTML Report]({html_report_url})", unsafe_allow_html=True)
            st.markdown(f"[Download PDF Report]({pdf_report_url})")

            # Display HTML report directly in an iframe if possible (Streamlit limitations apply)
            st.subheader("HTML Report Preview")
            st.components.v1.iframe(html_report_url, height=800, scrolling=True)

        else:
            st.error(f"Error during comparison: {response.status_code} - {response.text}")
    except requests.exceptions.ConnectionError:
        st.error("Could not connect to the FastAPI server. Please ensure it is running.")
    except Exception as e:
        st.error(f"An unexpected error occurred: {e}")
elif compare_button:
    st.warning("Please upload both PDF files to compare.")

st.markdown("""
<style>
    section.main > div {
        max-width: 1200px;
    }
</style>
""", unsafe_allow_html=True)