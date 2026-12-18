# StudyBrief AI 🎓

**An AI-powered study assistant that helps students understand their learning materials, ask questions, and study more effectively.**

StudyBrief AI is a web-based learning assistant that uses Retrieval-Augmented Generation (RAG) and AI agents to help students interact with their study documents. Students can upload PDFs, ask questions about their materials, generate quizzes and flashcards, and maintain their learning conversations in one place.

---

## ✨ Features

### 📚 AI-Powered PDF Learning
- Upload PDF study materials.
- Extract and process document text.
- Split documents into smaller chunks.
- Generate embeddings and store them in a vector database.
- Retrieve relevant information to answer questions.
- Ask questions based on uploaded learning materials.

### 🤖 AI Agent
- Uses an AI agent to interpret student requests.
- Connects the agent to study-related tools.
- Supports more flexible interactions than a basic question-answering pipeline.

### 💬 Chat and Conversation History
- Ask follow-up questions.
- Save conversations.
- View previous conversations.
- Continue studying from earlier discussions.

### 📝 Quizzes and Flashcards
- Generate quizzes from study materials.
- Attempt quizzes and track results.
- Generate flashcards to support revision.

### 🔐 Authentication
- User registration and login.
- Email OTP verification.
- Password reset.
- JWT-based authentication.

### 🎙️ Voice Features
- Voice input for asking questions.
- Read-aloud functionality for AI responses.

### 🌐 Language and Appearance
- Language selection (partially implemented).
- Light and dark themes.
- Dashboard interface with learning analytics.

---

## 🛠️ Technology Stack

### Frontend
- React 19
- Vite
- JavaScript
- CSS

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- Uvicorn

### AI and RAG
- LangChain
- LangGraph
- OpenRouter API
- Large Language Models (LLMs)
- Embedding models
- Retrieval-Augmented Generation (RAG)

### Data Storage
- SQLite
- ChromaDB

### Authentication and Communication
- JWT
- Email OTP verification
- SMTP

### Document Processing
- PyMuPDF

---

## 🏗️ Project Structure

```text
StudyBrief_AI/
│
├── backend/
│   ├── agent/
│   │   ├── agent.py
│   │   ├── model.py
│   │   └── tools.py
│   │
│   ├── auth/
│   ├── conversations/
│   ├── flashcards/
│   ├── quiz/
│   ├── rag/
│   ├── routes/
│   │
│   ├── tests/
│   │   ├── agent_tests/
│   │   │   ├── test_agent.py
│   │   │   ├── test_model.py
│   │   │   └── test_tools.py
│   │   │
│   │   ├── test_embedding.py
│   │   ├── test_llm.py
│   │   ├── test_pipline.py
│   │   ├── test_prompt_builder.py
│   │   ├── test_retriver.py
│   │   ├── test_text_splitter.py
│   │   ├── test_upload.py
│   │   └── test_vector_db.py
│   │
│   └── app.py
│
├── frontend/
│   ├── public/
│   └── src/
│       ├── api/
│       ├── components/
│       ├── pages/
│       ├── sound/
│       ├── speech/
│       ├── App.jsx
│       └── main.jsx
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── LICENSE
```

*This is a simplified project structure. Runtime databases, vector-store data, uploaded documents, virtual environments, dependency folders, and generated build files are excluded from version control.*

---

## ⚙️ Getting Started

### Prerequisites

Make sure you have installed:

- Python 3.12 or a compatible Python version.
- Node.js and npm.
- An OpenRouter API key.
- SMTP credentials for email functionality.

### 1. Clone the Repository

```bash
git clone https://github.com/estifanosx/StudyBrief_AI.git
cd StudyBrief_AI
```

### 2. Backend Setup

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows Git Bash:

```bash
source .venv/Scripts/activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create your local `.env` file from the example:

```bash
cp .env.example .env
```

Open `.env` and enter your own credentials and configuration values.

See the Environment Variables section below.

**Never commit your actual `.env` file, API keys, passwords, or authentication secrets to GitHub.**

### 4. Start the Backend

From the project root:

```bash
python -m uvicorn backend.app:app --reload --port 3000
```

Backend API:

```text
http://localhost:3000
```

Interactive API documentation:

```text
http://localhost:3000/docs
```

### 5. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install frontend dependencies:

```bash
npm install
```

Start the frontend development server:

```bash
npm run dev
```

Open the local URL displayed in your terminal by Vite.

---

## 🔑 Environment Variables

StudyBrief AI uses environment variables to configure AI services, authentication, and email delivery.

Create a `.env` file in the project root using `.env.example` as a template.

### AI Configuration

| Variable | Description |
|---|---|
| `OPENROUTER_API_KEY` | API key for accessing AI models through OpenRouter |
| `LLM_MODEL` | Language model identifier used to generate AI responses |
| `EMBEDDING_MODEL` | Embedding model identifier used to generate document and query embeddings |

### Authentication Configuration

| Variable | Description |
|---|---|
| `JWT_SECRET` | Secret used to sign and verify JWT tokens |
| `JWT_ALGORITHM` | JWT signing algorithm |
| `JWT_EXPIRE_MINUTES` | JWT token expiration time in minutes |
| `OTP_SECRET` | Secret used by the OTP functionality |

### Email Configuration

| Variable | Description |
|---|---|
| `SMTP_HOST` | SMTP server hostname |
| `SMTP_PORT` | SMTP server port |
| `SMTP_USERNAME` | SMTP account username |
| `SMTP_PASSWORD` | SMTP account password |
| `EMAIL_FROM` | Sender email address |

### Example `.env.example`

```env
# AI configuration
OPENROUTER_API_KEY=
LLM_MODEL=
EMBEDDING_MODEL=

# Authentication
JWT_SECRET=
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=60
OTP_SECRET=

# Email configuration
SMTP_HOST=
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=
EMAIL_FROM=
```

Use your own API key, model identifiers, email credentials, and strong randomly generated authentication secrets.

---

## 🧠 How It Works

StudyBrief AI combines document processing, semantic search, and language models.

### Retrieval-Augmented Generation (RAG) Workflow

1. A student uploads a PDF.
2. The backend extracts its text using PyMuPDF.
3. The extracted text is divided into smaller chunks.
4. An embedding model converts the chunks into numerical vectors.
5. The vectors are stored in ChromaDB.
6. The student asks a question.
7. The system converts the question into an embedding.
8. ChromaDB retrieves relevant document chunks.
9. The language model uses the retrieved context to generate an answer.

The AI agent extends this workflow by interpreting requests and using available study-related tools.

---

## 🧪 Testing

StudyBrief AI includes backend tests for its main RAG and AI agent components.

### Test Coverage

- PDF text extraction and upload processing.
- Text chunking and splitting.
- Embedding generation.
- Vector database operations.
- Document retrieval.
- Prompt building and LLM responses.
- AI agent behavior and tool execution.

### Test Organization

**`backend/tests/`**

Contains tests for the core backend and RAG components.

**`backend/tests/agent_tests/`**

Contains tests related to the AI agent, model, and available tools.

### Running Tests

From the project root, activate your virtual environment first.

If the tests use Python's `unittest` framework, run:

```bash
python -m unittest discover -s backend/tests -p "test_*.py"
```

Run individual agent test modules:

```bash
python -m backend.tests.agent_tests.test_agent
python -m backend.tests.agent_tests.test_model
python -m backend.tests.agent_tests.test_tools
```

Some tests may require valid API credentials and configured environment variables.

---

## 🔒 Security

StudyBrief AI includes authentication and user-access controls.

Security-related components include:

- JWT-based authentication.
- Password hashing.
- Email OTP verification.
- Protected backend routes.
- Environment-based secret configuration.

Security is an ongoing part of the project's development.

---

## 🚧 Current Development Status

| Feature | Status |
|---|---|
| PDF upload and RAG question answering | Working |
| AI agent and tools | Working |
| Chat history | Working |
| Registration and login | Working |
| Email OTP verification | Working |
| Password reset | Working |
| Quiz generation | Working |
| Flashcards | Working |
| Voice input and read-aloud | Working |
| Language selection and responses | Partial |
| Light/dark theme | Working |
| Dashboard analytics | Working |

---

## 🎯 Project Goal

The goal of StudyBrief AI is to make studying more interactive and efficient by combining personal study documents with AI-powered learning tools.

Instead of simply reading through large documents, students can interact with their materials, ask questions, test their understanding, and revise important concepts.

---

## 👨‍💻 Author

**Estifanos Bekele Tilaye**

Software Engineering Student

GitHub: [@estifanosx](https://github.com/estifanosx)

Project Repository: [StudyBrief AI](https://github.com/estifanosx/StudyBrief_AI)

---

## 📄 License

This project is licensed under the **MIT License**.

See the [LICENSE](LICENSE) file for details.
