## 🧠 Drive Copilot — Google Drive RAG Assistant

A **Retrieval-Augmented Generation (RAG)** app that connects to your **Google Drive**, retrieves relevant content from your Docs or PDFs, and answers questions intelligently — with clear citations.
Built using **LangChain v1**, **Streamlit**, and **OpenAI GPT-4o-mini**.

---

### 🚀 Features

* 🔗 **Google Drive Integration** – authenticate securely and browse your Drive folders
* 📂 **Smart Retrieval** – automatically indexes selected folders and extracts text from Docs, PDFs, or text files
* 🤖 **RAG-Powered Answers** – answers questions by grounding responses in the retrieved document chunks
* 📚 **Citations Included** – each answer references its original file sources
* ⚡ **Fast & Contextual** – optimized text chunking, semantic search, and vector retrieval
* 🧭 **Generalized Reasoning** – adapts to new Drives and business contexts

---

### 🏗️ Tech Stack

| Layer         | Tools / Libraries               |           |
| ------------- | ------------------------------- | --------- |
| Frontend      | Streamlit                       |           |
| Backend       | Python 3.11                     |           |
| RAG Framework | LangChain v1 (`                 | ` syntax) |
| Embeddings    | OpenAI Embeddings               |           |
| LLM           | OpenAI `gpt-4o-mini`            |           |
| Vector Store  | Chroma (in-memory)              |           |
| File Access   | Google Drive API                |           |

---

### 🧩 Folder Structure

```
📦 Drive-Copilot
 ┣ 📜 app.py                  # Streamlit frontend
 ┣ 📜 rag_pipeline.py         # Vectorization + RAG chain
 ┣ 📜 pipeline_utils.py       # File extraction + indexing logic
 ┣ 📜 drive_utils.py          # Google Drive auth + text extraction
 ┣ 📜 .env                    # Contains your OPENAI_API_KEY
 ┣ 📜 credentials.json        # Google OAuth credentials
 ┣ 📜 requirements.txt
 ┗ 📜 README.md
```

---

### ⚙️ Setup Instructions

#### 1️⃣ Clone & Install

```bash
git clone https://github.com/your-username/drive-copilot.git
cd drive-copilot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 2️⃣ Add Environment Variables

Create a `.env` file:

```bash
OPENAI_API_KEY=your_openai_key_here
```

#### 3️⃣ Add Google OAuth Credentials

Download your Google API credentials and save as:

```
credentials.json
```

Make sure your app has this scope:

```
https://www.googleapis.com/auth/drive.readonly
```

#### 4️⃣ Run Locally

```bash
streamlit run app.py
```

---

### 🧠 How It Works

1. **Authenticate Google Drive**

   * Secure OAuth flow connects to your personal Drive.
2. **Select Folder**

   * Choose a folder to index (supports PDFs, Google Docs, and text files).
3. **Build RAG Corpus**

   * Extracts text → splits into chunks → embeds → stores in Chroma.
4. **Ask Questions**

   * Type any natural language query → RAG retrieves best chunks → LLM answers with citations.

---

### 📚 Example Queries

| Query                                                                     | Answer Summary                                                              | Sources                                     |
| ------------------------------------------------------------------------- | --------------------------------------------------------------------------- | ------------------------------------------- |
| “How is the marketing strategy for Q3 2025 aligned with the RAG roadmap?” | Shows alignment between marketing goals and product roadmap themes.         | marketing_goals_q3.txt, product_roadmap.txt |
| “Who are the top RAG competitors?”                                        | Mentions Microsoft, MindOS, LlamaIndex, Vstorm, and open-source frameworks. | competitors.txt                             |
| “What differentiates our strategy from competitors?”                      | Highlights customer engagement, webinars, and loyalty programs.             | marketing_goals_q3.txt, competitors.txt     |

---


### 🔮 Future Improvements

* 🧱 Add reranker (e.g., Cohere or BGE) for improved context selection
* 💬 Convert interface into chat-style conversational UI
* 🧠 Implement feedback-based refinement loop
* ☁️ Persist embeddings to disk / Azure Blob for reuse

---

### 👩‍💻 Author

**Uzma Saajid**
AI Engineer
💼 Building intelligent, user-centered AI systems.
