Multi-agent collab structures:
- network - all talk to each other
- supervisor
- supervisor as tools - all agents are defined as tools for the supervisor
- hierarchical - supervisor on top, below there is an agent supervisor for every team
- This project: we will build a hierarchical agent system in LangGraph

30/1/2026:
- created conda environment called multi-agent
- can only activate it from CMD, not powershell
- installed jupyter lab inside of the environment from the CMD
- then i opened it with the vscode jupyter extension, and selected the environment as the kernel


31/1:
- Setup boilerplate code with Cursor - multi-agent RAG system with LangGraph
- Switched LLM provider from OpenAI to Google Gemini - better for portfolio diversity
- Deployed Redis locally via Docker - for caching and state management
- Deployed PGVector (PostgreSQL with pgvector extension) - proper vector store for RAG
- Fixed Pydantic validation error - widgets field needed flexible typing for different widget types
- Built custom debug UI for the multi-agent system - visual representation of agents, routing, vector search
- Added quick navigation buttons to all services - one-click access to Grafana, Prometheus, API docs, etc.
- Setting up langsmith - for LLM tracing
- Exploring MCP's to connect to cursor
- Connected GitHub MCP for repository management
