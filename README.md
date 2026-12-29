# ResearchMate
**From a rough idea to a research-ready proposal.**

ResearchMate is a conversational AI research mentor for PhD applicants, research-assistant applicants, students, and early-stage researchers. It interviews users before drafting: clarify motivation, scope, possible gaps, approach, constraints, and intended contribution; then propose a direction for approval; only then create a structured proposal.

## MVP
- Project creation and saved conversation history (SQLite)
- One-question-at-a-time discovery interview
- Direction summary and explicit approval gate
- Structured proposal generation
- Section-by-section editing
- Optional OpenAI-compatible LLM endpoint; heuristic demo mode works without a key

## Stack
FastAPI, SQLAlchemy, SQLite, vanilla HTML/CSS/JS, and any OpenAI-compatible chat-completions API.

## Run locally
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000.

Set `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL` in `backend/.env` to enable model-powered responses. Never commit `.env`.

## Product principles
1. Understand before generating.
2. Ask one useful question at a time.
3. Keep the researcher in control through an approval checkpoint.
4. Never fabricate papers, DOIs, datasets, experimental results, or novelty claims.
5. Label assumptions and unverified research-gap hypotheses.
6. Help users develop research judgement, not merely produce prose.

## API
- `GET /api/health`
- `POST /api/projects`
- `GET /api/projects`
- `GET /api/projects/{id}`
- `POST /api/projects/{id}/messages`
- `POST /api/projects/{id}/approve-direction`
- `POST /api/projects/{id}/proposal`
- `PATCH /api/projects/{id}/proposal/{section_key}`

## Roadmap
**Next:** tests, DOCX/PDF export, scholarly search (OpenAlex/Semantic Scholar/Crossref), evidence-linked literature review, PhD/RA opportunity adaptation, authentication and deployment hardening.

## Limitations
The demo fallback is heuristic, not a substitute for an LLM. Literature search and citation verification are not implemented. No authentication or production deployment hardening yet. Treat generated drafts as working material requiring academic review.

## License
MIT.
