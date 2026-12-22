EvalGuard AI is an AI-powered platform designed to evaluate, monitor, and improve the quality and reliability of Retrieval-Augmented Generation (RAG) applications.

The platform combines intelligent document retrieval, Agentic AI workflows, LLM-based evaluation, and observability tools to assess AI-generated responses and identify potential quality issues.
- Document Ingestion: Supports PDF, DOCX, TXT, and XLSX document processing.
- Intelligent Retrieval: Combines vector search and PostgreSQL Full-Text Search for relevant information retrieval.
- Agentic AI Workflow: Uses LangGraph to orchestrate query processing, planning, retrieval, and response generation.
- AI Response Evaluation: Uses LLM-based judging and RAG evaluation techniques to assess generated responses.
- Semantic Search: Leverages embeddings and vector similarity search.
- Conversation Memory: Maintains conversation context for context-aware interactions.
- Quality Monitoring: Provides evaluation and monitoring capabilities to identify potential issues in RAG pipelines.
- Performance Observability: Tracks execution costs, response quality, and system performance.
- Caching: Integrates Redis to improve performance and reduce repeated processing.
- External Integrations: Includes Slack and Monday.com integration modules.
- Approval Workflows: Includes API functionality for approval-related operations.
Category	Technologies
Backend	Python, FastAPI
Frontend	Next.js, React, TypeScript
AI / LLM	OpenAI API
AI Orchestration	LangGraph
Evaluation	RAGAS, LLM-as-a-Judge
Database	PostgreSQL
Vector Search	pgvector
Caching	Redis
Reranking	Cohere
Observability	LangSmith
Containerization	Docker, Docker Compose
```
EvalGuard-AI/
│
├── backend/
│   └── app/
│       ├── api/
│       │   ├── routers/
│       │   └── schemas/
│       │
│       ├── core/
│       ├── domain/
│       ├── evaluation/
│       ├── ingestion/
│       │   ├── chunking/
│       │   ├── indexing/
│       │   ├── metadata/
│       │   ├── ocr/
│       │   └── parsers/
│       │
│       ├── integrations/
│       ├── observability/
│       ├── orchestration/
│       └── main.py
│
├── frontend/
├── data/
│
├── .env.example
├── .gitignore
└── docker-compose.yml
```
Ensure you have the following installed:
- Python 3.12 or later
- Node.js and npm
- Docker Desktop
- Git
```
git clone https://github.com/ABHIARASI/EvalGuard-AI.git
cd EvalGuard-AI
```
Create a .env file using the example configuration:
```
cp .env.example .env
```
Add the required API credentials and configuration values to your .env file.

Security Note: Never commit your actual .env file, API keys, passwords, or other sensitive credentials to GitHub.
```
docker compose up -d
```
This starts the configured PostgreSQL and Redis services.
Navigate to the backend directory:
```
cd backend
```
Create a Python virtual environment:
```
python -m venv venv
```
Activate the environment.

Windows:
```
venv\Scripts\activate
```
Install the backend dependencies:
```
pip install -e .
```
Start the FastAPI development server:
```
uvicorn app.main:app --reload
```
Backend API documentation:

http://localhost:8000/docs
Open a separate terminal:
```
cd frontend
npm install
npm run dev
```
Access the frontend at:

http://localhost:3000

Note: Configure the frontend API URL and environment variables according to your local setup.
EvalGuard AI includes components designed to assess RAG application quality through:
- LLM-based evaluation.
- RAGAS evaluation techniques.
- Retrieval and response quality assessment.
- Baseline benchmarking.
- Online evaluation sampling.
- Performance and observability tracking.
These capabilities help analyze the reliability and effectiveness of AI-generated responses.
- Environment-based configuration.
- API credentials managed through environment variables.
- Configurable execution budgets.
- Controlled external integrations.
- Modular backend API architecture.
- Expanded evaluation dashboards and analytics.
- Additional retrieval and ranking strategies.
- Comprehensive automated testing.
- Advanced quality monitoring and reporting.
- Extended third-party integration support.
Abhi Arasi

GitHub: [@ABHIARASI](https://github.com/ABHIARASI)

Project Repository: [EvalGuard-AI](https://github.com/ABHIARASI/EvalGuard-AI)
