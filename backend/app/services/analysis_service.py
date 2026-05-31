import os
import re
import json
import math
from collections import Counter
from dotenv import load_dotenv
from app.models.project import Project

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

load_dotenv()

STOPWORDS = set("""
a an and are as at be by for from has have in into is it its of on or that the their this to was were with using use used we our paper study proposed method approach results result dataset data model system can will this these those there here also than then such based proposed
""".split())


def clean_words(text: str) -> list[str]:
    if not text:
        return []

    words = re.findall(r"[a-zA-Z]{3,}", text.lower())
    return [w for w in words if w not in STOPWORDS]


def clean_text(text: str) -> str:
    if not text:
        return ""

    text = re.sub(r"\S+@\S+", " ", text)
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9.,;:()/%\- ]+", " ", text)
    return text.strip()


def first_lines(text: str, n=8) -> str:
    lines = [line.strip() for line in text.splitlines() if len(line.strip()) > 10]
    return " ".join(lines[:n])[:1200]


def find_section(text: str, keywords: list[str], max_chars=1600) -> str:
    text = clean_text(text)
    lowered = text.lower()

    for kw in keywords:
        idx = lowered.find(kw.lower())
        if idx != -1:
            start = max(0, idx - 120)
            end = min(len(text), idx + max_chars)
            snippet = " ".join(text[start:end].split())
            return snippet[:1800]

    return "Not clearly mentioned in the paper."


def keyword_density_score(project_words: set[str], paper_words: list[str]) -> float:
    if not project_words or not paper_words:
        return 0.0

    paper_counter = Counter(paper_words)
    total_words = len(paper_words)

    matched_frequency = sum(paper_counter[word] for word in project_words if word in paper_counter)
    density = matched_frequency / max(1, total_words)

    return min(density * 18, 1.0)


def jaccard_score(project_words: set[str], paper_words: set[str]) -> float:
    if not project_words or not paper_words:
        return 0.0

    intersection = project_words.intersection(paper_words)
    union = project_words.union(paper_words)

    return len(intersection) / max(1, len(union))


def coverage_score(project_words: set[str], paper_words: set[str]) -> float:
    if not project_words:
        return 0.0

    matched = project_words.intersection(paper_words)
    return len(matched) / max(1, len(project_words))


def phrase_score(project_text: str, paper_text: str) -> float:
    project_text = clean_text(project_text).lower()
    paper_text = clean_text(paper_text).lower()

    important_phrases = []

    for part in re.split(r"[,.;:\n]", project_text):
        part = part.strip()
        words = clean_words(part)
        if 2 <= len(words) <= 6:
            important_phrases.append(" ".join(words))

    if not important_phrases:
        return 0.0

    matched = 0
    for phrase in important_phrases:
        if phrase in paper_text:
            matched += 1

    return matched / max(1, len(important_phrases))


def relevance(project: Project, text: str) -> tuple[float, str]:
    project_text = f"""
    {project.title}
    {project.domain}
    {project.problem_statement}
    {project.objective}
    {project.keywords}
    """

    cleaned_paper = clean_text(text)

    project_words_list = clean_words(project_text)
    paper_words_list = clean_words(cleaned_paper)

    project_words = set(project_words_list)
    paper_words = set(paper_words_list)

    if not project_words or not paper_words:
        return 0.0, "Not enough project idea or paper text to calculate relevance."

    paper_counter = Counter(paper_words_list)

    title_words = set(clean_words(project.title or ""))
    domain_words = set(clean_words(project.domain or ""))
    problem_words = set(clean_words(project.problem_statement or ""))
    objective_words = set(clean_words(project.objective or ""))
    keyword_words = set(clean_words(project.keywords or ""))

    def match_ratio(source_words: set[str]) -> float:
        if not source_words:
            return 0.0
        return len(source_words.intersection(paper_words)) / max(1, len(source_words))

    title_score = match_ratio(title_words)
    domain_score = match_ratio(domain_words)
    problem_score = match_ratio(problem_words)
    objective_score = match_ratio(objective_words)
    keyword_score = match_ratio(keyword_words)
    project_coverage = match_ratio(project_words)

    matched_words = sorted(project_words.intersection(paper_words))

    matched_frequency = sum(paper_counter[word] for word in matched_words)
    density_score = matched_frequency / max(1, len(paper_words_list))
    density_score = min(density_score * 25, 1.0)

    phrase_score_value = phrase_score(project_text, cleaned_paper)

    raw_score = (
        keyword_score * 0.25 +
        objective_score * 0.20 +
        problem_score * 0.18 +
        domain_score * 0.12 +
        title_score * 0.10 +
        project_coverage * 0.08 +
        density_score * 0.04 +
        phrase_score_value * 0.03
    )

    score = round(min(100.0, max(0.0, raw_score * 100)), 2)

    matched_field_count = 0

    if keyword_score >= 0.30:
        matched_field_count += 1
    if objective_score >= 0.25:
        matched_field_count += 1
    if problem_score >= 0.20:
        matched_field_count += 1
    if domain_score >= 0.50:
        matched_field_count += 1
    if title_score >= 0.30:
        matched_field_count += 1

    if matched_field_count >= 4 and score < 70:
        score = 70.0
    elif matched_field_count >= 3 and score < 60:
        score = 60.0
    elif matched_field_count >= 2 and score < 45:
        score = 45.0

    if score >= 75:
        level = "High relevance"
    elif score >= 55:
        level = "Good relevance"
    elif score >= 35:
        level = "Moderate relevance"
    else:
        level = "Low relevance"

    reason = (
        f"{level} because the paper matches project-related terms such as "
        + (", ".join(matched_words[:15]) if matched_words else "only a few direct terms")
        + ". The score is calculated dynamically using project title match, domain match, problem-statement match, objective match, keyword match, overall project coverage, keyword frequency, and phrase overlap."
    )

    return score, reason

def make_rule_based_gap_and_improvement(project: Project, text: str) -> tuple[str, str, float, str]:
    lowered = text.lower()
    gaps = []
    improvements = []

    checks = [
        (
            ["real-world", "deployment", "implemented", "case study", "prototype"],
            "Real-world deployment or practical prototype testing is not clearly explained.",
            "Add a working prototype, deployment flow, and real-world testing section."
        ),
        (
            ["dataset", "database", "experimental data", "data collection", "data source"],
            "Dataset/database details are not clearly mentioned.",
            "Use a clear dataset or database and explain how data is collected, stored, and evaluated."
        ),
        (
            ["scalability", "large scale", "performance", "latency", "response time"],
            "Scalability and performance testing are not strongly discussed.",
            "Add scalability testing, response-time measurement, and performance comparison."
        ),
        (
            ["security", "privacy", "authentication", "access control", "encryption"],
            "Security/privacy handling is weak or not clearly explained.",
            "Add privacy protection, authentication, access control, and secure data handling."
        ),
        (
            ["user study", "usability", "feedback", "survey"],
            "User feedback or usability evaluation is not clearly shown.",
            "Add user testing, feedback collection, and usability improvements."
        ),
        (
            ["automation", "recommendation", "decision support", "ranking"],
            "Automation or decision-support capability is not clearly highlighted.",
            "Add automated ranking, recommendation, and decision-support logic."
        ),
    ]

    for keywords, gap, improvement in checks:
        if not any(k in lowered for k in keywords):
            gaps.append(gap)
            improvements.append(improvement)

    if not gaps:
        gaps.append("The paper covers the major expected areas, but practical extension can still improve novelty.")
        improvements.append("Improve the project by adding stronger implementation depth, evaluation metrics, and real-world usability.")

    novelty_score = min(100.0, round(50 + len(gaps) * 7, 2))

    novelty_reason = (
        "Novelty can be improved by addressing the missing areas found in the paper, especially "
        + ", ".join(gaps[:2]).lower()
    )

    return " ".join(gaps[:4]), " ".join(improvements[:4]), novelty_score, novelty_reason


def rule_based_analysis(project: Project, filename: str, text: str) -> dict:
    cleaned = clean_text(text)

    title = first_lines(text, 2) or filename
    abstract = find_section(cleaned, ["abstract", "summary"])
    methodology = find_section(cleaned, ["methodology", "method", "approach", "proposed system", "architecture"])
    dataset = find_section(cleaned, ["dataset", "database", "data set", "data collection", "experimental data", "data source"])
    result = find_section(cleaned, ["result", "results", "accuracy", "performance", "evaluation", "experiment"])
    limitation = find_section(cleaned, ["limitation", "limitations", "drawback", "challenge", "challenges"])
    future_scope = find_section(cleaned, ["future work", "future scope", "conclusion", "further research"])

    score, reason = relevance(project, cleaned)
    gap_matrix, improvement, novelty_score, novelty_reason = make_rule_based_gap_and_improvement(project, cleaned)

    return {
        "title": title,
        "abstract": abstract,
        "methodology": methodology,
        "dataset": dataset,
        "result": result,
        "limitation": limitation,
        "future_scope": future_scope,
        "gap_matrix": gap_matrix,
        "improvement": improvement,
        "relevance_score": score,
        "relevance_reason": reason,
        "novelty_score": novelty_score,
        "novelty_reason": novelty_reason,
    }


def ai_available() -> bool:
    return (
        os.getenv("USE_AI", "").lower() == "true"
        and bool(os.getenv("GROQ_API_KEY"))
        and OpenAI is not None
    )


def groq_analysis(project: Project, filename: str, text: str) -> dict:
    cleaned = clean_text(text)

    # Better accuracy than 7000, still not too slow
    paper_sample = cleaned[:15000]

    project_idea = f"""
Project Title: {project.title}
Domain: {project.domain}
Problem Statement: {project.problem_statement}
Objective: {project.objective}
Keywords: {project.keywords}
"""

    prompt = f"""
You are analyzing a research paper for a student project decision support system.

Project idea:
{project_idea}

Paper filename:
{filename}

Paper extracted text:
{paper_sample}

Return ONLY valid JSON with these exact keys:
{{
  "title": "",
  "abstract": "",
  "methodology": "",
  "dataset": "",
  "result": "",
  "limitation": "",
  "future_scope": "",
  "gap_matrix": "",
  "improvement": "",
  "novelty_score": 0,
  "novelty_reason": ""
}}

Meaning of fields:
- title: proper paper title if found.
- abstract: short summary of the paper's abstract.
- methodology: what method/system/approach the paper uses.
- dataset: dataset, database, data source, or storage method used.
- result: main output, evaluation, or finding of the paper.
- limitation: weakness or limitation of the paper.
- future_scope: future work or possible extension mentioned or implied.
- gap_matrix: missing parts, weak areas, or research gaps found in the paper.
- improvement: clear improvement points the user can add to their own project based on this paper.
- novelty_score: percentage from 0 to 100 showing how much novelty opportunity this paper gives to the user's project.
- novelty_reason: explain how the user's project can become more novel using the gaps.

Rules:
- Write clear useful insights from the actual PDF text.
- Each text field should be 2 to 4 sentences.
- Do not copy broken PDF fragments directly.
- Do not invent dataset names if not clearly given.
- If a field is not clearly mentioned, write "Not clearly mentioned in the paper."
- gap_matrix should focus on missing evaluation, missing dataset, weak scalability, weak privacy, weak implementation, weak real-world testing, or missing automation.
- improvement should be practical points the user can add to their project.
- novelty_score must be a number from 0 to 100.
- Return only JSON. No explanation outside JSON.
"""

    client = OpenAI(
        api_key=os.getenv("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1",
    )

    model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You extract structured research paper insights and return only valid JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.1,
    )

    content = response.choices[0].message.content.strip()
    content = content.replace("```json", "").replace("```", "").strip()

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        return rule_based_analysis(project, filename, text)

    required_text_keys = [
        "title",
        "abstract",
        "methodology",
        "dataset",
        "result",
        "limitation",
        "future_scope",
        "gap_matrix",
        "improvement",
        "novelty_reason",
    ]

    for key in required_text_keys:
        if key not in data or data[key] in [None, ""]:
            data[key] = "Not clearly mentioned in the paper."

    try:
        data["novelty_score"] = float(data.get("novelty_score", 0.0))
    except Exception:
        data["novelty_score"] = 0.0

    # Important: relevance is calculated by backend, not trusted from AI
    backend_score, backend_reason = relevance(project, cleaned)
    data["relevance_score"] = backend_score
    data["relevance_reason"] = backend_reason

    return data


def analyse_paper_text(project: Project, filename: str, text: str) -> dict:
    if ai_available():
        try:
            return groq_analysis(project, filename, text)
        except Exception as e:
            print("Groq AI analysis failed, falling back to rule-based analysis:", str(e))
            return rule_based_analysis(project, filename, text)

    return rule_based_analysis(project, filename, text)