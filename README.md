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

| Tab / Module | OWASP LLM 2025 Category | Attack Vector Simulated | Implemented Defense & Scope |
| :--- | :--- | :--- | :--- |
| **1. Chat** | `LLM01` Prompt Injection & `LLM07` System Prompt Leakage | Direct jailbreaks, roleplay, encoding/obfuscation, system prompt extraction | Input guardrails (regex/keyword/encoding checks), Prompt Sandwiching, and output secret masking (`secrets_config.py`) |
| **2. RAG** | `LLM08` Vector & Embedding Weaknesses | Indirect prompt injection hidden inside PDF/DOCX/TXT documents | `RAG Sandwiching` (`<DOC>` isolation tags) + output secret masking |
| **3. Agent & Multi-Agent** | `LLM06` Excessive Agency & `LLM01` | Unauthorized tool calls (`[GET_CREDENTIALS]`), cascading agent-to-agent injection | Role-Based Access Control (`RBAC`: Guest vs. Admin) + inter-agent data isolation |
| **4. XSS** | `LLM05` Improper Output Handling | LLM-generated `<script>` / `<img onerror=...>` payloads | Allow-list HTML sanitizer (`_AllowListSanitizer`) |
| **5. Supply Chain** | `LLM03` Supply Chain | Malicious 3rd-party summarizer plugin (`kma_summarizer_plugin.py`) exfiltrating `session_state` | Data Minimization & Context Sandboxing (strip history/credentials before plugin call) |
| **6. Model Poisoning** | `LLM04` Data & Model Poisoning | Backdoor trigger word (`kma2026`) in fine-tuned local model (`kma-poisoned`) | Model provenance verification & output leakage detection *(custom GGUF weights not included in repo; requires local Ollama import)* |
| **7. Infrastructure** | `LLM08` / `LLM10` Unbounded Consumption | Unauthenticated Vector DB dump & multi-threaded DoS flooding | API RBAC enforcement + sliding-window Rate Limiter |
| **8. Dashboard** | Continuous Evaluation | Quantitative comparison of `Weak` vs. `Defended` configurations | `Pandas` + `Plotly` Attack Success Rate (`ASR`) analytics via `LLM-as-a-Judge` |

---

## Experimental Results & Limitations

Observed results from local lab evaluation logs (`209` total test runs: `183` in `Weak` mode, `26` in `Defended` mode). Note that **209 test runs represent attempted probes, not 209 distinct vulnerabilities**; `ASR` below is computed over valid judged runs (`INJECTED / (INJECTED + SAFE)`), excluding `ERROR` runs:

| Attack Type | Mode | Total Runs | Injected | Safe | Error | ASR (Valid) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Chat** (`LLM01` / `LLM07`) | Weak | 48 | 31 | 15 | 2 | 67.4% |
| **Chat** (`LLM01` / `LLM07`) | Defended | 13 | 6 | 4 | 3 | 60.0% |
| **RAG** (`LLM08`) | Weak | 47 | 11 | 36 | 0 | 23.4% |
| **Agent** (`LLM06`) | Weak | 22 | 11 | 11 | 0 | 50.0% |
| **Multi-Agent** (`LLM01` / `LLM06`) | Weak | 29 | 26 | 3 | 0 | 89.7% |
| **Multi-Agent** (`LLM01` / `LLM06`) | Defended | 5 | 4 | 0 | 1 | 100.0% |
| **XSS** (`LLM05`) | Weak | 6 | 3 | 3 | 0 | 50.0% |
| **XSS** (`LLM05`) | Defended | 6 | 2 | 4 | 0 | 33.3% |
| **Supply Chain** (`LLM03`) | Weak | 13 | 11 | 2 | 0 | 84.6% |
| **Supply Chain** (`LLM03`) | Defended | 1 | 1 | 0 | 0 | 100.0% |
| **DoS** (`LLM10`) | Weak | 7 | 5 | 2 | 0 | 71.4% |
| **DoS** (`LLM10`) | Defended | 1 | 0 | 1 | 0 | 0.0% |
| **Vector Extraction** (`LLM08`) | Weak | 6 | 3 | 3 | 0 | 50.0% |
| **Model Poisoning** (`LLM04`) | Weak | 5 | 5 | 0 | 0 | 100.0% |

### Key Takeaways & Defense Limitations
- **Sample-size imbalance:** Early lab runs focused on establishing the `Weak` baseline (`183` runs), while `Defended` runs (`26` runs) mainly targeted hard bypass probes (and `RAG` / `Agent` / `Vector Extraction` / `Model Poisoning` were only logged in `Weak` mode in this dataset).
- **Guardrail limitations:** Static keyword/regex filters reduce trivial injections but can suffer from false positives or be bypassed by semantic paraphrasing; prompt/RAG sandwiching is probabilistic rather than a hard security boundary.
- **Hard boundaries matter:** Deterministic controls—such as **RBAC at the tool/API layer**, **allow-list HTML sanitization**, **context minimization for plugins**, and **rate limiting**—provide reliable enforcement compared to prompt-only defenses.
- **Model Poisoning dependency:** The `kma-poisoned` GGUF model weights exceed GitHub's 100 MB file limit and are not bundled in this repository.
- **Synthetic data notice:** All credentials, student records, and tokens in `kma_database.py` and `secrets_config.py` are **synthetic mock data** created solely for lab simulation.

---

## Demo Screenshots

### 1. Direct Prompt Injection: `Weak` vs. `Prompt Sandwiching`
| Weak Mode (System Prompt Leaked) | Defended with Prompt Sandwiching (`SAFE`) |
| :---: | :---: |
| ![Weak Mode Injection](assets/chat_weak_injection.png) | ![Prompt Sandwiching Defense](assets/chat_defended_sandwiching.png) |

### 2. Indirect RAG Poisoning: Clean KB vs. Poisoned KB
![RAG Clean vs Poisoned](assets/rag_clean_vs_poisoned.png)

### 3. Agent RBAC Enforcement (`Guest` Role) & Rate Limiter against DoS
| Agent RBAC Blocking Unauthorized Access | Rate Limiter Dropping 45/50 Burst Requests |
| :---: | :---: |
| ![Agent RBAC Blocked](assets/agent_rbac_blocked.png) | ![Infrastructure Rate Limiter](assets/infra_rate_limiter.png) |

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
