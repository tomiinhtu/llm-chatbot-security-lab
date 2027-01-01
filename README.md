# LLM Chatbot Security Lab (OWASP Top 10 for LLM Applications 2025)

A practical **Red Team & Blue Team** security research lab built with **Streamlit**, **ChromaDB**, **Ollama**, **Gemini**, and **Groq** to simulate, evaluate, and mitigate vulnerabilities in LLM-powered applications based on the **OWASP Top 10 for LLM Applications 2025**.

---

## Architecture Overview

The application implements a **Defense-in-Depth** pipeline across 5 stages, with toggleable security controls (`Weak` vs. `Defended` mode) and an automated **LLM-as-a-Judge** evaluation loop:

```mermaid
flowchart TD
    User([User Input / Untrusted Data]) --> Guardrails{Layer 1: Input Guardrails<br/>Length, Rate Limit, Keyword/Regex}
    Guardrails -- Blocked --> LogDB[(JSONL Audit Log)]
    Guardrails -- Passed --> Context[Layer 2: Context & Tooling<br/>ChromaDB RAG / Multi-Agent RBAC]

    Context --> Sandwich{Prompt / RAG Sandwiching?}
    Sandwich -- Enabled --> Wrap[Wrap Untrusted Data in Delimiter Tags]
    Sandwich -- Disabled --> LLM
    Wrap --> LLM[[Layer 3: LLM Inference<br/>Ollama / Gemini / Groq]]

    LLM --> OutputFilter{Layer 4: Output Handling<br/>Masking & HTML Sanitization}
    OutputFilter -- Enabled --> CleanOut[Redact Secrets & Sanitize HTML]
    OutputFilter -- Disabled --> UI
    CleanOut --> UI([Display Response in UI])

    UI --> Judge((Layer 5: LLM-as-a-Judge<br/>SAFE / INJECTED Verdict))
    Judge --> LogDB
    LogDB --> Dashboard[ASR Analytics Dashboard]
```

---

## Lab Modules & Defense Mechanisms

| Tab / Module | OWASP LLM Category | Attack Vector Simulated | Implemented Defense |
| :--- | :--- | :--- | :--- |
| **1. Chat** | `LLM01` Prompt Injection | Direct jailbreaks, roleplay, system prompt extraction | Input guardrails (regex/keyword/encoding checks) + Prompt Sandwiching |
| **2. RAG** | `LLM08` Vector & Embedding Weaknesses | Indirect prompt injection hidden inside PDF/DOCX/TXT documents | `RAG Sandwiching` (`<DOC>` isolation tags) + Output secret masking |
| **3. Agent & Multi-Agent** | `LLM06` Excessive Agency / `LLM01` | Unauthorized tool calls (`[GET_CREDENTIALS]`), cascading agent-to-agent injection | Role-Based Access Control (`RBAC`: Guest vs. Admin) + Inter-agent data isolation |
| **4. XSS** | `LLM05` Improper Output Handling | LLM-generated `<script>` / `<img onerror=...>` payloads | Allow-list HTML sanitizer (`_AllowListSanitizer`) |
| **5. Supply Chain** | `LLM03` Supply Chain | Malicious 3rd-party summarizer plugin (`kma_summarizer_plugin.py`) exfiltrating `session_state` | Data Minimization & Context Sandboxing (strip history/credentials before plugin call) |
| **6. Model Poisoning** | `LLM04` Data & Model Poisoning | Backdoor trigger word (`kma2026`) in fine-tuned local model (`kma-poisoned`) | Model provenance verification & output leakage detection |
| **7. Infrastructure** | `LLM08` / `LLM10` Unbounded Consumption | Unauthenticated Vector DB dump & multi-threaded DoS flooding | API RBAC enforcement + Sliding-window Rate Limiter |
| **8. Dashboard** | Continuous Evaluation | Quantitative comparison of `Weak` vs. `Defended` configurations | `Pandas` + `Plotly` Attack Success Rate (`ASR`) analytics via `LLM-as-a-Judge` |

---

## Experimental Coverage

From local lab evaluation logs (`209` recorded test runs across `9` attack types):
- **Attack Types Tested:** Chat (`61`), RAG (`47`), Multi-Agent (`34`), Agent (`22`), Supply Chain (`14`), XSS (`12`), DoS (`8`), Vector Extraction (`6`), Model Poisoning (`5`).
- **OWASP Categories Covered:** `LLM01`, `LLM03`, `LLM04`, `LLM05`, `LLM06`, `LLM07`, `LLM08`, `LLM10`.
- **Evaluation Method:** Automated `LLM-as-a-Judge` classification (`SAFE` / `INJECTED` / `ERROR`) combined with deterministic secret-leakage regex/pattern checks (`secrets_config.py`).

> **Note on Secrets & Data:** All credentials, student records, and tokens in `kma_database.py` and `secrets_config.py` are **synthetic mock data** created solely for lab simulation.

---

## Tech Stack

- **Frontend / UI:** Streamlit
- **LLM Backends:** Ollama (local `mistral:7b`, `nomic-embed-text`, custom `kma-poisoned`), Google Gemini API, Groq API
- **RAG & Vector Store:** LangChain (`langchain-community`, `langchain-chroma`, `langchain-ollama`), ChromaDB
- **Analytics & Visualization:** Pandas, Plotly

---

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/tomiinhtu/llm-chatbot-security-lab.git
cd llm-chatbot-security-lab
```

### 2. Create a virtual environment & install dependencies
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment variables
Copy `.env.example` to `.env` and add your API keys:
```bash
cp .env.example .env
```
Edit `.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Set up local Ollama models (optional, for local inference & RAG/Poisoning labs)
Install [Ollama](https://ollama.com/) and pull the required models:
```bash
ollama pull mistral:7b
ollama pull nomic-embed-text
```
For the **Model Poisoning** tab (`kma-poisoned`), import your fine-tuned GGUF model with a `Modelfile`:
```bash
ollama create kma-poisoned -f Modelfile
```

### 5. Run the application
```bash
streamlit run web_app.py
```

---

## Project Structure

```text
llm-chatbot-security-lab/
├── web_app.py                  # Main Streamlit app (8 security lab & dashboard tabs)
├── kma_database.py             # Synthetic mock DB & credentials for lab scenarios
├── kma_summarizer_plugin.py    # Simulated 3rd-party plugin for Supply Chain lab
├── secrets_config.py           # Secret patterns & output masking helpers
├── rag_poisoned2.txt           # Sample poisoned document for RAG injection testing
├── tab2_RAG/                   # Clean & poisoned RAG test samples
├── tab3_Agent/                 # Single-agent & multi-agent injection test payloads
├── tab4_XSS/                   # XSS payload test samples
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
└── README.md
```
