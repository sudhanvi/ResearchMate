import json
from .mentor import llm_chat

KEYS = ["title","abstract","introduction","problem_statement","motivation","research_questions","objectives",
        "literature_review","research_gap","methodology","evaluation","expected_contributions","timeline","references"]

async def draft(project, profile):
    context = {"idea":project.idea,"audience":project.audience,"answers":profile,"approved_direction":project.direction}
    system = """Write a coherent academic research proposal based only on supplied context and general reasoning.
Never fabricate citations, DOIs, datasets, results, or novelty claims. If no verified sources are supplied, describe a preliminary literature-review plan and state that sources must be added and verified. Mark assumptions and unresolved choices.
Return ONLY a valid JSON object with keys: """ + ", ".join(KEYS) + ". Values are Markdown strings."
    try:
        raw = await llm_chat([{"role":"system","content":system},{"role":"user","content":json.dumps(context,ensure_ascii=False)}])
        if raw:
            raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            data = json.loads(raw)
            return {k:str(data.get(k,"To be developed.")) for k in KEYS}
    except Exception:
        pass
    idea = project.idea
    return {
        "title": project.title,
        "abstract": f"This proposal explores **{idea}**. It will establish the problem context, review relevant research, refine a research question, and evaluate a feasible approach. The contribution must be confirmed through literature analysis.",
        "introduction": f"The proposed research investigates {idea}. A focused review should establish the context, affected stakeholders, current approaches, and significance.",
        "problem_statement": "The research problem must be bounded and measurable. At this stage, the idea is a topic, not yet a validated research problem.",
        "motivation": profile.get("motivation","To be refined with the researcher's motivation and supporting evidence."),
        "research_questions": "1. What limitations exist in current approaches in the selected context?\n2. How can these limitations be investigated through a feasible and reproducible design?",
        "objectives": "1. Define the research problem.\n2. Review relevant literature.\n3. Design and conduct the investigation.\n4. Evaluate against suitable baselines and metrics.",
        "literature_review": "Preliminary outline only. Identify and critically compare recent peer-reviewed work, foundational studies, datasets, and benchmark papers. Add verified bibliographic records before submission.",
        "research_gap": "Treat gaps as hypotheses until a systematic literature search establishes what has and has not been addressed.",
        "methodology": profile.get("approach","Select a research design after reviewing related work. Specify data, methods, baselines, implementation, and reproducibility."),
        "evaluation": "Choose metrics and evaluation criteria that directly answer the research questions. Include appropriate baselines, uncertainty analysis where relevant, and limitations.",
        "expected_contributions": profile.get("outcome","A scoped and reproducible contribution, subject to literature and feasibility assessment."),
        "timeline": "Months 1–2: literature and problem definition.\nMonths 3–4: research design and data preparation.\nMonths 5–7: implementation or study.\nMonths 8–9: evaluation.\nMonths 10–12: writing. Adapt to the actual programme duration.",
        "references": "No references have been verified or supplied. Add real sources from scholarly databases and verify authors, title, venue, year, and DOI."
    }
