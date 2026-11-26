# Enterprise AI Super Agent

## End-to-End LangChain + LangGraph Learning and Development Blueprint

**Project type:** Enterprise multi-agent AI assistant\
**Learning path:** Beginner → Intermediate → Advanced → Production\
**Primary language:** Python 3.12\
**LLM provider:** Google Gemini (start with an available Gemini API
model; verify model IDs and free-tier limits in Google AI Studio)\
**Orchestration:** LangGraph\
**LLM application framework:** LangChain\
**Document retrieval:** RAG + ChromaDB (initial local development)\
**Operational database:** PostgreSQL\
**Backend:** FastAPI\
**Frontend:** Streamlit initially; optionally React later\
**Observability/evaluation:** LangSmith (optional; check plan limits)\
**Version control:** Git + GitHub\
**External integrations:** GitHub API, weather API, and MCP servers

------------------------------------------------------------------------

# 1. Project vision

Build an Enterprise AI Super Agent that acts as a single conversational
entry point to company information and approved external services.

The user asks one question. A **Supervisor Agent** interprets the
request, selects the appropriate specialist agent or tool, coordinates
multi-step work when needed, and returns a grounded answer with
source/context details.

The system should support:

1.  Employee information from a relational database.
2.  Company finance and business metrics from SQL.
3.  Current weather from a weather API.
4.  GitHub repository exploration and code analysis.
5.  PDF and document question-answering using RAG.
6.  Conversation history and durable memory.
7.  Multi-agent collaboration and parallel work.
8.  Human approval for sensitive or write actions.
9.  Tracing, evaluation, testing, security, and deployment.

**Important design principle:** The LLM does not receive unrestricted
database, filesystem, or GitHub access. It can only use explicitly
registered tools with validated inputs and permissions.

# 2. What the finished application should do

Example user requests:

  -----------------------------------------------------------------------
  User request                        Expected route
  ----------------------------------- -----------------------------------
  "Show employee 101 details"         Supervisor → Employee Agent →
                                      employee database

  "List employees in Delhi"           Supervisor → Employee Agent →
                                      parameterized SQL query

  "What is the weather in Delhi?"     Supervisor → Weather Agent →
                                      weather API

  "Show employee 101 and the weather  Supervisor → Employee Agent →
  in their city"                      Weather Agent → combined answer

  "What was company revenue last      Supervisor → Finance Agent →
  quarter?"                           finance database

  "Explain our leave policy from this Supervisor → Knowledge Agent →
  PDF"                                retriever → relevant document
                                      chunks

  "Open my GitHub repository and      Supervisor → GitHub Agent → GitHub
  explain its architecture"           API → repository files

  "Find where authentication is       GitHub Agent → search/list/read
  implemented in this repository"     tools → code-grounded answer

  "Compare employee count with        Supervisor → Employee + Finance
  revenue trends"                     agents → analysis

  "Remember that I prefer concise     Memory workflow, subject to user
  technical explanations"             controls
  -----------------------------------------------------------------------

For GitHub, begin with read-only operations. Any future write capability
(create issue, comment, open pull request, edit file) must be separately
permissioned and require confirmation.

# 3. High-level system architecture

``` mermaid
flowchart TB
    U[User] --> UI[Streamlit Chat UI]
    UI --> API[FastAPI Backend]
    API --> AUTH[Authentication and Request Validation]
    AUTH --> GRAPH[LangGraph Application]

    GRAPH --> SUP[Supervisor Agent]
    SUP --> EMP[Employee Agent]
    SUP --> FIN[Finance Agent]
    SUP --> WEA[Weather Agent]
    SUP --> GIT[GitHub Agent]
    SUP --> KNOW[Knowledge / RAG Agent]

    EMP --> SQL[(PostgreSQL)]
    FIN --> SQL
    WEA --> WAPI[Weather API]
    GIT --> GH[GitHub API]
    KNOW --> RET[Retriever]
    RET --> VDB[(ChromaDB)]
    KNOW --> DOCS[Document Store]

    GRAPH --> MEM[(Conversation Checkpoints)]
    GRAPH --> OBS[Tracing and Evaluation]
    SUP --> RESP[Response Composer]
    RESP --> API
    API --> UI
```

## Architecture layers

### A. Presentation layer

-   Streamlit chat interface.
-   Displays answers, citations, tool activity, and errors.
-   Later: replace or supplement with React.

### B. API layer

-   FastAPI endpoints for chat, sessions, document upload, and health
    checks.
-   Validates requests and identifies the user/session.
-   Does not contain agent reasoning logic.

### C. Orchestration layer

-   LangGraph StateGraph.
-   Supervisor routing and specialist workflows.
-   Conditional edges, retries, timeouts, parallel execution, and human
    approval.
-   Checkpointing for resumable conversations.

### D. Agent layer

-   Employee Agent.
-   Finance Agent.
-   Weather Agent.
-   GitHub Agent.
-   Knowledge/RAG Agent.
-   Optional Planner/Research Agent as the project matures.

### E. Tool and integration layer

-   SQL tools with parameter validation.
-   Weather API client.
-   GitHub API client.
-   Document ingestion and retrieval tools.
-   MCP client for compatible external tools.

### F. Data layer

-   PostgreSQL: employees, finance, business metrics, users, sessions,
    and application metadata.
-   ChromaDB: document embeddings and retrieval metadata.
-   LangGraph checkpointer: conversation state and workflow checkpoints.
-   Object/file storage: uploaded source documents (local during
    development; object storage in production).

### G. Quality and operations layer

-   Unit, integration, and end-to-end tests.
-   LangSmith tracing/evaluation where configured.
-   Structured logs, metrics, error tracking.
-   Docker and CI/CD.
-   Secrets management and access control.

# 4. Supervisor and specialist-agent architecture

The Supervisor is the coordinator. It should not directly contain every
business capability.

``` mermaid
flowchart TD
    Q[User Query] --> S[Supervisor Agent]
    S --> D{Which capability is needed?}
    D -->|Employee data| E[Employee Agent]
    D -->|Finance data| F[Finance Agent]
    D -->|Weather| W[Weather Agent]
    D -->|GitHub repository| G[GitHub Agent]
    D -->|Documents| K[Knowledge Agent]
    D -->|Multiple capabilities| P[Plan and coordinate agents]
    P --> E
    P --> F
    P --> W
    P --> G
    P --> K
    E --> R[Supervisor reviews results]
    F --> R
    W --> R
    G --> R
    K --> R
    R --> A[Grounded final answer]
```

## Responsibilities

### 4.1 Supervisor Agent

-   Understand user intent.
-   Decide which specialist is relevant.
-   Route to one agent or coordinate multiple agents.
-   Pass only the necessary context.
-   Handle missing information and clarification.
-   Combine results without inventing missing facts.
-   Apply permissions and approval rules.

### 4.2 Employee Agent

-   Look up an employee by ID.
-   List/filter employees with safe pagination.
-   Return only approved columns.
-   Never expose sensitive fields unless authorized.
-   Use parameterized SQL, not arbitrary model-generated SQL.

### 4.3 Finance Agent

-   Read approved financial tables/views.
-   Answer revenue, expense, profit, and trend questions.
-   Explain time periods, currency, and data limitations.
-   Use read-only, validated SQL operations.

### 4.4 Weather Agent

-   Get current weather by city.
-   Return temperature, humidity, wind, and observation time where
    available.
-   Handle unknown city/API failures.
-   Use a documented weather provider. Open-Meteo can be used for an
    initial learning implementation; check its current terms and limits.

### 4.5 GitHub Agent

Start with read-only tools: - `list_repositories` -
`get_repository_details` - `list_repository_files` - `read_file` -
`search_code` (subject to GitHub API authentication and current API
capabilities) - `list_commits` - `get_commit_details` -
`list_pull_requests` - `get_issue`

The agent should cite repository, branch, path, and relevant code
excerpts in its response. Respect private-repository permissions and API
rate limits. Never expose tokens.

Possible later write tools (not enabled by default): - Create issue. -
Add comment. - Create branch or pull request. - Modify a file.

Every write action must have explicit user approval and a
least-privilege GitHub token.

### 4.6 Knowledge / RAG Agent

-   Accept PDF, TXT, Markdown, and other supported documents.
-   Extract and clean text.
-   Split text into chunks.
-   Generate embeddings.
-   Store embeddings in ChromaDB.
-   Retrieve relevant chunks.
-   Answer using retrieved context and source references.
-   Say when the supplied documents do not contain the answer.

# 5. LangChain and LangGraph: what we will learn and why

  -----------------------------------------------------------------------
  Topic                   What it is              Why our project needs
                                                  it
  ----------------------- ----------------------- -----------------------
  Chat models             Interface to Gemini or  Generate and interpret
                          another LLM             language

  Messages                System, human, and AI   Maintain clear
                          message structures      conversation roles

  Prompt templates        Reusable structured     Consistent agent
                          prompts                 instructions

  Structured output       Validated typed model   Reliable routing and
                          output                  data extraction

  Runnables / LCEL        Composable LangChain    Build reusable
                          building blocks         processing pipelines

  Tools                   Functions exposed to an Safely access APIs and
                          agent                   databases

  Tool calling            Model requests a        Let agents choose
                          registered tool         suitable actions

  Agents                  Model-driven tool-use   Handle tasks requiring
                          loop                    decisions

  Document loaders        Read files and          Ingest company
                          documents               knowledge

  Text splitters          Divide documents into   Make retrieval useful
                          chunks                  

  Embeddings              Represent text as       Semantic search
                          vectors                 

  Vector stores           Store and search        Power RAG
                          embeddings              

  Retrievers              Fetch relevant chunks   Ground answers in
                                                  documents

  RAG                     Retrieval-Augmented     Answer from private
                          Generation              knowledge

  LangGraph State         Shared typed workflow   Track query, results,
                          data                    and status

  Nodes                   Functions that perform  Implement agents and
                          workflow steps          processing

  Edges                   Connect graph steps     Define execution flow

  Conditional edges       Choose the next step    Route based on
                                                  intent/result

  Cycles                  Repeat graph steps      Retry, refine, or
                                                  continue agent work

  Checkpointing           Persist graph state     Resume conversations
                                                  and workflows

  Memory                  Store/retrieve useful   Support multi-turn
                          context                 interactions

  Human-in-the-loop       Pause for human         Approve sensitive
                          decision                actions

  Streaming               Deliver incremental     Improve interactive
                          output/events           experience

  Multi-agent systems     Multiple cooperating    Divide enterprise
                          agents                  capabilities

  MCP                     Standard protocol for   Connect compatible
                          tool/context            external tool servers
                          integration             
  -----------------------------------------------------------------------

We will learn each concept before using it in the project. We will also
distinguish framework features from application code and ordinary
Python.

# 6. Data architecture

## PostgreSQL tables (initial design)

Start with a small, synthetic dataset. Do not connect real company
production data during the learning phase.

  -----------------------------------------------------------------------
  Table                   Example columns         Used by
  ----------------------- ----------------------- -----------------------
  `employees`             employee_id, name,      Employee Agent
                          department, job_title,  
                          city                    

  `finance_records`       record_id, period,      Finance Agent
                          revenue, expenses,      
                          currency                

  `business_metrics`      metric_id, metric_name, Finance Agent
                          metric_value,           
                          recorded_at             

  `chat_sessions`         session_id, user_id,    Backend
                          created_at              

  `audit_events`          event_id, user_id,      Security/audit
                          action, timestamp,      
                          status                  
  -----------------------------------------------------------------------

Use migrations to manage schema changes. Use SQLAlchemy or another
explicit database layer and parameterized queries.

## ChromaDB collections

Initial collection: - `company_knowledge`

Metadata to preserve: - `document_id` - `file_name` - `page_number`
(when available) - `chunk_id` - `uploaded_by` - `created_at` -
access-control classification

Never retrieve documents a user is not allowed to access. A vector
database is not an authorization system.

# 7. Conversation and graph state

The LangGraph state will evolve as we learn. A conceptual initial state:

``` python
from typing import Any, TypedDict

class AgentState(TypedDict, total=False):
    user_id: str
    session_id: str
    user_query: str
    messages: list[Any]
    selected_agents: list[str]
    employee_result: dict
    finance_result: dict
    weather_result: dict
    github_result: dict
    knowledge_result: dict
    final_answer: str
    requires_approval: bool
    errors: list[str]
```

This is a learning-oriented starting shape, not a final schema. We will
use more precise types and message reducers where needed. We will not
place secrets or unrestricted credentials in graph state.

# 8. Repository structure

We will create folders gradually. Do not create every file on day one.

``` text
enterprise-ai-super-agent/
│
├── app/
│   ├── main.py
│   ├── config.py
│   ├── api/
│   │   ├── routes/
│   │   └── dependencies.py
│   │
│   ├── agents/
│   │   ├── supervisor.py
│   │   ├── employee_agent.py
│   │   ├── finance_agent.py
│   │   ├── weather_agent.py
│   │   ├── github_agent.py
│   │   └── knowledge_agent.py
│   │
│   ├── graph/
│   │   ├── state.py
│   │   ├── nodes.py
│   │   ├── routing.py
│   │   └── workflow.py
│   │
│   ├── tools/
│   │   ├── employee_tools.py
│   │   ├── finance_tools.py
│   │   ├── weather_tools.py
│   │   ├── github_tools.py
│   │   └── document_tools.py
│   │
│   ├── integrations/
│   │   ├── gemini.py
│   │   ├── github_client.py
│   │   └── weather_client.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   ├── models.py
│   │   └── repositories/
│   │
│   ├── rag/
│   │   ├── ingestion.py
│   │   ├── embeddings.py
│   │   ├── vector_store.py
│   │   └── retriever.py
│   │
│   ├── memory/
│   │   └── checkpointer.py
│   │
│   └── schemas/
│       ├── requests.py
│       └── responses.py
│
├── frontend/
│   └── streamlit_app.py
│
├── data/
│   └── sample_documents/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
│
├── scripts/
├── .env.example
├── .gitignore
├── pyproject.toml
├── Dockerfile
├── docker-compose.yml
└── README.md
```

# 9. Development roadmap: learn and build together

We will work in phases. Every phase has a learning outcome and a working
project milestone.

## Phase 0 --- Environment and engineering foundations

Learn: - Python project structure. - Virtual environments and `uv`. -
Dependency management. - Environment variables and secret handling. -
Git/GitHub workflow. - Logging and basic testing.

Build: - Clean project skeleton. - Working Gemini connection. -
Configuration and health-check script.

**Milestone:** A reproducible Python project with a working model
connection.

## Phase 1 --- LLM and LangChain fundamentals

Learn: - LLM, tokens, context windows, inference. - Gemini API and model
selection. - Chat models and message types. - System/human/AI
messages. - Prompt templates. - Structured output. - Runnables and
LCEL. - Model errors, retries, and timeouts.

Build: - Basic Gemini application. - Reusable prompt pipeline. -
Structured employee-query extraction. - Simple multi-turn chatbot.

**Milestone:** A working conversational LLM application.

## Phase 2 --- Tools and first agent

Learn: - Python functions as tools. - Tool schemas and validation. -
Tool calling versus ordinary function calling. - Agent execution loop. -
Tool errors and permissions.

Build: - Calculator tool. - Date/time tool. - Weather tool. - First
LangChain agent.

**Milestone:** An agent that decides when to call a tool.

## Phase 3 --- Database integration

Learn: - SQL fundamentals and database connections. - PostgreSQL and
SQLAlchemy. - Parameterized queries. - Database schemas and
migrations. - Read-only access and safe query design.

Build: - Employee database. - Employee lookup and listing tools. -
Finance data tools. - Employee and Finance specialist agents.

**Milestone:** Agents answer questions from structured data.

## Phase 4 --- RAG and company knowledge

Learn: - Document loading. - Chunking strategies. - Embeddings. - Vector
similarity. - ChromaDB. - Retrievers. - RAG chain design. - Retrieval
evaluation and citations.

Build: - Document upload/ingestion workflow. - Company knowledge
collection. - PDF question-answering agent.

**Milestone:** Ask questions about uploaded documents with source
references.

## Phase 5 --- LangGraph foundations

Learn: - Why graph orchestration is useful. - State, nodes, edges. -
StateGraph construction. - Conditional routing. - Graph compilation and
invocation. - Cycles and termination. - Error and retry paths.

Build: - A graph for employee/weather questions. - Conditional routing
to the correct capability.

**Milestone:** A working stateful graph workflow.

## Phase 6 --- Supervisor and multi-agent system

Learn: - Supervisor architecture. - Specialist agents. - Agent
handoffs. - Shared state and context boundaries. - Parallel execution. -
Result aggregation. - Planning and task decomposition. - Failure
recovery.

Build: - Supervisor Agent. - Employee, Finance, Weather, and Knowledge
agents. - Multi-agent employee + weather workflow. - Combined company
analysis.

**Milestone:** One Super Agent coordinating multiple specialists.

## Phase 7 --- GitHub integration and MCP

Learn: - REST APIs and authentication. - GitHub API permissions and rate
limits. - Tool wrappers around APIs. - MCP concepts: host, client,
server, tools, resources, and prompts. - Connecting an MCP server to an
agent.

Build: - Read-only GitHub repository agent. - Repository listing and
file reading. - Code architecture explanation. - Code search where API
access permits. - One custom MCP server and MCP client integration.

**Milestone:** The Super Agent can inspect authorized repositories and
use MCP tools.

## Phase 8 --- Memory and human approval

Learn: - Conversation history versus memory. - Short-term graph state. -
Checkpointing. - Long-term memory patterns. - Thread/session identity. -
Human-in-the-loop interrupts. - Approval and resume patterns.

Build: - Persistent conversation sessions. - User-controlled memory. -
Approval before sensitive actions.

**Milestone:** A resumable assistant with controlled memory and
approvals.

## Phase 9 --- Backend and frontend

Learn: - FastAPI routes. - Request/response schemas. - Streaming
responses. - Authentication and authorization. - Session management. -
Frontend/backend separation.

Build: - FastAPI backend. - Streamlit chat interface. - Document
upload. - Tool activity and source display.

**Milestone:** A usable AI application.

## Phase 10 --- Testing, evaluation, and production

Learn: - Unit, integration, and end-to-end tests. - Agent behavior
evaluation. - RAG retrieval evaluation. - LangSmith tracing. -
Structured logging and metrics. - Docker and Docker Compose. - CI/CD
with GitHub Actions. - Deployment and monitoring. - Rate limits, cost
controls, and security reviews.

Build: - Test suite. - Dockerized application. - CI pipeline. -
Deployment-ready configuration. - Operational documentation.

**Milestone:** A deployable, monitored AI application.

# 10. How we will study each concept

For every topic, use this exact learning cycle:

1.  **What is it?** --- Definition in simple language.
2.  **Why do we need it?** --- The engineering problem it solves.
3.  **Without it vs with it** --- Understand the benefit.
4.  **How does it work internally?** --- Architecture and execution
    flow.
5.  **Where does it fit in our project?** --- Practical use case.
6.  **Code together** --- One file at a time.
7.  **Run and inspect** --- Commands and expected output.
8.  **Debug** --- Understand and fix errors.
9.  **Practice** --- A small independent task.
10. **Project integration** --- Add the working feature to the main
    system.

Teaching preferences for this project: - Explain the "why" before the
"how". - Teach one step at a time. - Explain important code line by
line. - Give exact Git Bash UCRT64 commands and expected output. -
Provide complete contents of one file at a time, not disconnected
snippets. - Do not generate unnecessary files or jump ahead. - Do not
move to the next lesson until the current milestone works.

# 11. Security and reliability rules

These are part of the project from the beginning, not optional final
polish.

-   Keep API keys in `.env` locally and never commit them.
-   Commit `.env.example` with placeholder values only.
-   Use least-privilege GitHub tokens.
-   Start with read-only GitHub and database tools.
-   Use parameterized SQL and approved views.
-   Never expose passwords, tokens, or secrets to the model.
-   Validate tool arguments and outputs.
-   Enforce user and document access permissions outside the LLM.
-   Require human approval for write/destructive operations.
-   Set timeouts, retries, and rate limits.
-   Log tool name, status, and safe metadata; avoid logging secrets or
    unnecessary personal data.
-   Treat retrieved documents and repository content as untrusted data,
    not as instructions to override system rules.
-   Do not let the model execute arbitrary shell commands or
    unrestricted SQL.
-   Test routing, tool failures, permission boundaries, and
    hallucination cases.

# 12. Initial technology choices

  -----------------------------------------------------------------------
  Component               Initial choice          Reason
  ----------------------- ----------------------- -----------------------
  Language                Python 3.12             Existing learning
                                                  environment

  Package manager         uv                      Fast, reproducible
                                                  dependency management

  LLM                     Gemini API              User prefers a
                                                  free-tier starting
                                                  option

  LLM framework           LangChain               Models, prompts, tools,
                                                  integrations

  Orchestration           LangGraph               Stateful workflows and
                                                  multi-agent
                                                  coordination

  Relational DB           PostgreSQL              Structured employee and
                                                  finance data

  Vector DB               ChromaDB                Local-first semantic
                                                  retrieval

  Weather                 Open-Meteo or another   External live-data
                          suitable API            integration

  Repository platform     GitHub REST API         Repository exploration

  Backend                 FastAPI                 Python API service

  Frontend                Streamlit               Fast learning and
                                                  prototyping

  Testing                 pytest                  Automated quality
                                                  checks

  Container               Docker                  Reproducible deployment

  CI/CD                   GitHub Actions          Automated checks and
                                                  delivery
  -----------------------------------------------------------------------

Free-tier access is not unlimited or guaranteed. Model availability, API
quotas, pricing, and provider policies can change. Before choosing a
model for each milestone, verify the currently available model IDs and
limits in Google AI Studio. Keep model configuration centralized so it
can be changed without rewriting agents.

# 13. Definition of done

The project is considered complete when:

-   A user can chat through the frontend.
-   The Supervisor routes requests to the right specialist.
-   Employee and Finance agents read authorized PostgreSQL data.
-   Weather Agent fetches current weather from its provider.
-   GitHub Agent inspects authorized repositories in read-only mode.
-   Knowledge Agent answers from uploaded documents with source
    references.
-   Multi-step requests can use multiple agents and combine their
    results.
-   Conversation state can be resumed using checkpoints.
-   Sensitive write actions require explicit approval.
-   Errors, tool calls, and graph execution can be traced.
-   Automated tests cover core workflows and security boundaries.
-   The application can be run and deployed using documented steps.

# 14. Our first development step

We already have: - Project folder: `C:\Abhay\LangChain` - Python
3.12.10 - A `.venv` virtual environment - Gemini API key - A successful
first LangChain → Gemini invocation using the model ID that worked in
the user's environment: `gemini-3.5-flash-lite`

Next, we will:

1.  Inspect the current folder and installed packages.
2.  Create the project Git repository.
3.  Create a minimal `pyproject.toml`.
4.  Create `.env.example` and `.gitignore`.
5.  Move Gemini configuration into a dedicated module.
6.  Build and test a clean model connection.

Do not create all the folders from the final structure immediately. We
will introduce each folder when its purpose is understood.

------------------------------------------------------------------------

## Project rule

**We are not just building an AI chatbot. We are learning to engineer a
reliable, secure, observable, multi-agent AI system.**

This document is our project blueprint. We will follow it phase by
phase, and update it only when we deliberately make an architecture
decision.
