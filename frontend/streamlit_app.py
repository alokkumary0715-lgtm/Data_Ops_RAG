import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="DataOps Intelligence",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 DataOps Intelligence")

st.caption(
    "AI-powered Data Engineering Troubleshooting Assistant"
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar
with st.sidebar:

    st.header("Settings")

    top_k = st.slider(
        "Retrieval Top K",
        min_value=1,
        max_value=10,
        value=3
    )

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    # Backend health check
    st.header("System Status")

    try:
        health = requests.get(
            f"{API_URL}/health",
            timeout=5
        )

        if health.status_code == 200:
            st.success("Backend Online")
        else:
            st.error("Backend Unhealthy")

    except requests.exceptions.RequestException:
        st.error("Backend Offline")

    st.divider()

    # Document upload
    st.header("Knowledge Base")

    uploaded_file = st.file_uploader(
        "Upload document",
        type=["pdf", "txt", "md"]
    )

    if st.button("Upload & Index"):

        if uploaded_file is None:
            st.warning("Select a document first.")

        elif uploaded_file.size > 10 * 1024 * 1024:
            st.error("Maximum file size is 10 MB.")

        else:
            with st.spinner("Processing document..."):

                try:

                    files = {
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type
                        )
                    }

                    response = requests.post(
                        f"{API_URL}/documents/upload",
                        files=files,
                        timeout=300
                    )

                    response.raise_for_status()

                    result = response.json()

                    st.success(result["message"])

                    st.write(
                        "Chunks indexed:",
                        result["chunks_indexed"]
                    )

                except requests.exceptions.Timeout:
                    st.error("Document processing timed out.")

                except requests.exceptions.RequestException:
                    st.error("Document upload failed.")

    st.divider()

    # List indexed documents
    st.subheader("Indexed Documents")

    try:

        response = requests.get(
            f"{API_URL}/documents/",
            timeout=10
        )

        response.raise_for_status()

        result = response.json()

        st.metric(
            "Total Documents",
            result["total_documents"]
        )

        with st.expander("View Documents"):

            for document in result["documents"]:
                st.write(document["filename"])

    except requests.exceptions.RequestException:
        st.warning("Unable to load documents.")
# Display assistant response
def display_response(result):

    st.markdown(result["answer"])

    if result.get("abstained"):
        st.warning("Insufficient knowledge base evidence")

    citations = result.get("citations", [])

    if citations:
        with st.expander("Retrieved Sources"):
            for source in citations:
                st.write(source)

    metrics = result.get("metrics", {})

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Retrieval",
        f"{metrics.get('retrieval_latency', 0):.2f}s"
    )

    col2.metric(
        "Generation",
        f"{metrics.get('generation_latency', 0):.2f}s"
    )

    col3.metric(
        "Total Latency",
        f"{metrics.get('total_latency', 0):.2f}s"
    )

    st.caption(f"Model: {result.get('model')}")


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        if message["role"] == "user":
            st.markdown(message["content"])

        else:
            display_response(message["result"])


# User input
query = st.chat_input(
    "Ask a Data Engineering question..."
)

if query:

    st.session_state.messages.append({
        "role": "user",
        "content": query
    })

    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):

        with st.spinner("Searching knowledge base..."):

            try:

                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "query": query,
                        "top_k": top_k
                    },
                    timeout=240
                )

                response.raise_for_status()

                result = response.json()

                display_response(result)

                st.session_state.messages.append({
                    "role": "assistant",
                    "result": result
                })

            except requests.exceptions.Timeout:

                st.error("Request timed out.")

            except requests.exceptions.ConnectionError:

                st.error(
                    "Backend unavailable. Start FastAPI."
                )

            except requests.exceptions.RequestException:

                st.error("Unable to process request.")