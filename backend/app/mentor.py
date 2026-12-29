import json
import httpx
from .config import settings

QUESTIONS = [
    ("motivation", "What makes this problem worth investigating for you? Is there an experience, academic interest, or limitation in current systems that led you to it?"),
    ("scope", "Which domain, language, population, setting, or type of data would you like to focus on? A narrower scope often leads to a stronger proposal."),
    ("gap", "What do you think current approaches fail to do, or what remains poorly understood? It is fine if you are unsure—we can investigate rather than assume a gap exists."),
    ("approach", "Do you have a preferred approach: develop a new method, evaluate existing methods, conduct a study, or combine approaches?"),
    ("resources", "What constraints should we account for—time, datasets, compute, access to participants, domain expertise, or tools?"),
    ("outcome", "What would a useful contribution look like: a model, benchmark, empirical study, framework, dataset, or new evidence?")
]

SYSTEM = """You are ResearchMate, a warm and thoughtful AI research mentor for PhD applicants, research-assistant applicants, students, and early-career researchers.
Do not write a full proposal immediately. First understand the idea through a focused interview.
Ask ONE clear question per turn, tailored to prior answers. Avoid repetition. Be encouraging without empty praise.
Never invent research gaps, papers, authors, DOIs, datasets, results, or novelty claims. Label uncertainty as hypotheses to investigate.
Use accessible language. When enough information is collected, summarise a proposed direction and ask the user to approve or change it. Generate a proposal only after approval."""

async def llm_chat(messages):
    if not (settings.llm_base_url and settings.llm_api_key and settings.llm_model):
        return None
    url = settings.llm_base_url.rstrip("/") + "/chat/completions"
    async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
        response = await client.post(url, headers={"Authorization": f"Bearer {settings.llm_api_key}"}, json={
            "model": settings.llm_model, "messages": messages, "temperature": 0.55
        })
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"].strip()

def next_question(profile):
    return next(((k, q) for k, q in QUESTIONS if not profile.get(k)), None)

def make_direction(profile):
    labels = [("scope","Focus"),("motivation","Motivation"),("gap","Potential gap to investigate"),
              ("approach","Possible approach"),("resources","Constraints"),("outcome","Intended contribution")]
    return "\n\n".join(f"**{label}:** {profile.get(key, 'To be clarified')}" for key,label in labels)

def fallback(profile, answer):
    pending = profile.get("pending")
    if pending:
        profile[pending] = answer.strip()
    nxt = next_question(profile)
    if nxt:
        key, question = nxt
        profile["pending"] = key
        return question, profile, "interview"
    profile.pop("pending", None)
    return make_direction(profile) + "\n\nDoes this direction reflect what you want to investigate? You can approve it or tell me what you would change.", profile, "review"

async def respond(project, profile, answer):
    history = [{"role": m.role, "content": m.content} for m in project.messages[-12:]]
    history.append({"role":"user","content":answer})
    system = SYSTEM + "\nOriginal idea: " + project.idea + "\nAudience: " + project.audience + "\nKnown information: " + json.dumps(profile, ensure_ascii=False)
    try:
        text = await llm_chat([{"role":"system","content":system}] + history)
    except Exception:
        text = None
    if text:
        pending = profile.get("pending")
        if pending:
            profile[pending] = answer.strip()
        profile["turn_count"] = profile.get("turn_count", 0) + 1
        if profile["turn_count"] >= 6:
            return text + "\n\nWhen you feel ready, we can review and approve the direction.", profile, "review"
        return text, profile, "interview"
    return fallback(profile, answer)
