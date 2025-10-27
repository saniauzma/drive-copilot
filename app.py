import streamlit as st
from drive_utils import authenticate, list_folders, list_files_in_folder
from pipeline_utils import process_multiple_drive_files

st.set_page_config(page_title="Drive Copilot", page_icon="🤖", layout="wide")
st.title("📁 AI Copilot for Google Drive")
st.caption("Retrieval-Augmented Generation (RAG) over your Drive documents")

# Step 1: Connect Google Drive
if "service" not in st.session_state:
    if st.button("🔗 Connect Google Drive"):
        try:
            st.session_state.service = authenticate()
            st.success("✅ Connected to Google Drive successfully!")
        except Exception as e:
            st.error(f"❌ Google Drive connection failed: {e}")


@st.cache_data(ttl=300)
def get_folders_cached(_service):
    """Fetch folders from Google Drive, cached for 5 minutes."""
    return list_folders(_service)


@st.cache_data(ttl=300)
def get_files_cached(_service, folder_id):
    """Fetch files in a folder from Google Drive, cached for 5 minutes."""
    return list_files_in_folder(_service, folder_id)


# Step 2: Choose a folder
if "service" in st.session_state:
    service = st.session_state.service

    try:
        folders = get_folders_cached(service)
        if not folders:
            st.warning("No folders found in your Drive.")
        else:
            folder_names = [f["name"] for f in folders]
            selected_folder = st.selectbox("📁 Choose a Drive folder:", folder_names)

            if selected_folder:
                folder_id = next(
                    f["id"] for f in folders if f["name"] == selected_folder
                )
                files = get_files_cached(service, folder_id)

                if not files:
                    st.info("No files found in this folder.")
                else:
                    st.write(f"### Files in '{selected_folder}'")
                    for f in files:
                        st.markdown(f"- `{f['name']}` ({f['mimeType']})")

                    # Step 3: Build RAG corpus from all files in the folder
                    if st.button("⚙️ Index Entire Folder for Q&A"):
                        with st.spinner("📚 Building vector store from all files..."):
                            try:
                                rag_chain, file_count = process_multiple_drive_files(
                                    service, files
                                )
                                st.session_state.rag_chain = rag_chain
                                st.success(
                                    f"✅ Indexed {file_count} files successfully!"
                                )
                            except Exception as e:
                                st.error(f"❌ Failed to index folder: {e}")

    except Exception as e:
        st.error(f"⚠️ Could not list folders: {e}")

# Step 4: Ask questions across all indexed files
if "rag_chain" in st.session_state:
    st.divider()

    st.markdown("### 💬 Ask a question across all indexed documents")
    question = st.text_input("Enter your question:", key="user_question")

    ask_clicked = st.button("🚀 Ask")

    if ask_clicked:
        if not question.strip():
            st.warning("⚠️ Please enter a question before asking.")
        with st.spinner("🤔 Retrieving relevant context and generating answer..."):
            try:
                # Get retriever from vectordb if you stored it;
                # else call the retriever via a helper - here we re-run retrieval for debug:
                # Note: if you didn't store vectordb externally, you can get context via
                result = st.session_state.rag_chain.invoke({"question": question})
                st.markdown("### 🧠 Answer")
                st.write(result)

                # Debug: show retrieved sources (re-run retriever separately if available)
                st.markdown("#### 🔎 Retrieved context preview (first 3 chunks)")
                # If you saved vectordb in session, do:
                if "vectordb" in st.session_state:
                    docs = st.session_state.vectordb.as_retriever().invoke(question)
                    for d in docs[:3]:
                        st.write(f"**Source:** {d.metadata.get('source')}")
                        st.write(d.page_content[:300])
                        st.write("---")
            except Exception as e:
                st.error(f"❌ Error while generating answer: {e}")


# Step 5: Clear session (optional)
if st.button("🔄 Reset Session"):
    st.session_state.clear()
    st.rerun()
    st.success("✅ Session reset successfully!")
