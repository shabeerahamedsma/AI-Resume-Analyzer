import re
from collections import Counter
from dataclasses import dataclass
from typing import Dict, List, Set, Tuple

from pypdf import PdfReader


STOPWORDS: Set[str] = {
    "a",
    "about",
    "after",
    "all",
    "also",
    "an",
    "and",
    "any",
    "are",
    "as",
    "at",
    "be",
    "because",
    "been",
    "before",
    "being",
    "between",
    "both",
    "but",
    "by",
    "can",
    "did",
    "do",
    "does",
    "for",
    "from",
    "had",
    "has",
    "have",
    "he",
    "her",
    "here",
    "him",
    "his",
    "how",
    "i",
    "if",
    "in",
    "into",
    "is",
    "it",
    "its",
    "me",
    "more",
    "most",
    "my",
    "no",
    "not",
    "of",
    "on",
    "or",
    "our",
    "out",
    "she",
    "so",
    "than",
    "that",
    "the",
    "their",
    "them",
    "then",
    "there",
    "these",
    "they",
    "this",
    "to",
    "too",
    "under",
    "up",
    "very",
    "was",
    "we",
    "were",
    "what",
    "when",
    "where",
    "which",
    "who",
    "why",
    "will",
    "with",
    "you",
    "your",
}

SKILL_CATALOG: List[str] = [
    "python",
    "java",
    "c++",
    "c#",
    "javascript",
    "typescript",
    "go",
    "rust",
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "redis",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "linux",
    "git",
    "github",
    "flask",
    "fastapi",
    "django",
    "streamlit",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "nlp",
    "spacy",
    "nltk",
    "langchain",
    "machine learning",
    "deep learning",
    "data analysis",
    "power bi",
    "tableau",
    "excel",
    "spark",
    "hadoop",
    "airflow",
    "ci/cd",
    "jenkins",
    "pytest",
    "api",
    "rest",
    "graphql",
]

ACTION_VERBS: Set[str] = {
    "built",
    "created",
    "developed",
    "designed",
    "implemented",
    "improved",
    "optimized",
    "delivered",
    "led",
    "managed",
    "reduced",
    "increased",
    "automated",
    "collaborated",
    "launched",
}

SECTION_PATTERNS: Dict[str, List[str]] = {
    "summary": [r"\bsummary\b", r"\bprofile\b", r"\bobjective\b"],
    "experience": [r"\bexperience\b", r"\bwork experience\b", r"\bemployment\b"],
    "education": [r"\beducation\b", r"\bacademic\b"],
    "skills": [r"\bskills\b", r"\btechnical skills\b"],
    "projects": [r"\bprojects\b", r"\bpersonal projects\b"],
    "certifications": [r"\bcertifications\b", r"\blicenses\b"],
}


@dataclass
class ResumeSignals:
    word_count: int
    email_found: bool
    phone_found: bool
    linkedin_found: bool
    github_found: bool
    quantified_achievement_found: bool
    bullet_line_count: int
    action_verb_count: int


def extract_text_from_pdf(file_obj) -> str:
    reader = PdfReader(file_obj)
    page_text = []
    for page in reader.pages:
        page_text.append(page.extract_text() or "")
    return normalize_text("\n".join(page_text))


def normalize_text(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def tokenize(text: str) -> List[str]:
    return re.findall(r"[a-zA-Z][a-zA-Z0-9+#./-]*", text.lower())


def extract_keywords(text: str, top_n: int = 20) -> List[str]:
    tokens = tokenize(text)
    filtered = [t for t in tokens if t not in STOPWORDS and len(t) > 2]
    common = Counter(filtered).most_common(top_n * 2)
    keywords = []
    for token, _ in common:
        if token not in keywords:
            keywords.append(token)
        if len(keywords) == top_n:
            break
    return keywords


def detect_sections(text: str) -> Dict[str, bool]:
    lower_text = text.lower()
    sections: Dict[str, bool] = {}
    for section, patterns in SECTION_PATTERNS.items():
        sections[section] = any(re.search(pattern, lower_text) for pattern in patterns)
    return sections


def extract_skills(text: str) -> List[str]:
    lower_text = text.lower()
    found: List[str] = []
    for skill in SKILL_CATALOG:
        if any(char in skill for char in "+#/"):
            if skill in lower_text:
                found.append(skill)
            continue
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, lower_text):
            found.append(skill)
    return sorted(set(found))


def keyword_overlap(resume_text: str, target_text: str) -> Tuple[List[str], List[str], float]:
    resume_tokens = set(tokenize(resume_text))
    target_keywords = extract_keywords(target_text, top_n=20)
    if not target_keywords:
        return [], [], 0.0

    matched = [kw for kw in target_keywords if kw in resume_tokens]
    missing = [kw for kw in target_keywords if kw not in resume_tokens]
    overlap_ratio = len(matched) / len(target_keywords)
    return matched, missing, overlap_ratio


def collect_signals(text: str) -> ResumeSignals:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    tokens = tokenize(text)

    email_found = bool(re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text))
    phone_found = bool(re.search(r"(\+\d{1,3}\s*)?(\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4})", text))
    linkedin_found = "linkedin.com" in text.lower()
    github_found = "github.com" in text.lower()
    quantified_achievement_found = bool(re.search(r"\b\d+%|\$\d+|\b\d{2,}\b", text))

    bullet_line_count = 0
    for line in lines:
        if re.match(r"^[-*•]\s+", line):
            bullet_line_count += 1

    action_verb_count = sum(1 for t in tokens if t in ACTION_VERBS)

    return ResumeSignals(
        word_count=len(tokens),
        email_found=email_found,
        phone_found=phone_found,
        linkedin_found=linkedin_found,
        github_found=github_found,
        quantified_achievement_found=quantified_achievement_found,
        bullet_line_count=bullet_line_count,
        action_verb_count=action_verb_count,
    )


def compute_score(
    signals: ResumeSignals,
    sections: Dict[str, bool],
    skills: List[str],
    overlap_ratio: float,
    target_provided: bool,
) -> Tuple[int, Dict[str, int]]:
    contact_score = 0
    contact_score += 4 if signals.email_found else 0
    contact_score += 3 if signals.phone_found else 0
    contact_score += 3 if (signals.linkedin_found or signals.github_found) else 0

    important_sections = ["summary", "experience", "education", "skills", "projects"]
    section_score = round((sum(1 for s in important_sections if sections.get(s)) / len(important_sections)) * 25)

    skill_score = min(25, len(skills) * 2)

    if target_provided:
        keyword_score = round(overlap_ratio * 20)
    else:
        keyword_score = min(20, signals.action_verb_count + (5 if signals.quantified_achievement_found else 0))

    formatting_score = 0
    if 300 <= signals.word_count <= 900:
        formatting_score += 8
    elif 200 <= signals.word_count <= 1100:
        formatting_score += 5
    else:
        formatting_score += 2

    if signals.bullet_line_count >= 6:
        formatting_score += 6
    elif signals.bullet_line_count >= 3:
        formatting_score += 4
    else:
        formatting_score += 1

    if signals.quantified_achievement_found:
        formatting_score += 6
    else:
        formatting_score += 2

    formatting_score = min(20, formatting_score)

    breakdown = {
        "contact": contact_score,
        "sections": section_score,
        "skills": skill_score,
        "keywords": keyword_score,
        "formatting": formatting_score,
    }
    total = min(100, sum(breakdown.values()))
    return total, breakdown


def build_suggestions(
    signals: ResumeSignals,
    sections: Dict[str, bool],
    skills: List[str],
    missing_keywords: List[str],
    target_provided: bool,
) -> List[str]:
    suggestions: List[str] = []

    if not signals.email_found or not signals.phone_found:
        suggestions.append("Add a clear contact header with professional email and phone number.")

    if not signals.linkedin_found and not signals.github_found:
        suggestions.append("Include a LinkedIn or GitHub profile link for recruiter credibility.")

    for section in ["summary", "experience", "education", "skills"]:
        if not sections.get(section):
            suggestions.append(f"Add a dedicated '{section.title()}' section heading.")

    if signals.word_count < 300:
        suggestions.append("Resume is too short. Expand achievements, impact, and key projects.")
    elif signals.word_count > 1000:
        suggestions.append("Resume is long. Trim repetitive lines and keep strongest impact bullets.")

    if signals.bullet_line_count < 4:
        suggestions.append("Use more bullet points for experience to improve readability.")

    if not signals.quantified_achievement_found:
        suggestions.append("Add quantified impact (percentages, numbers, savings, scale) in experience bullets.")

    if len(skills) < 8:
        suggestions.append("Add relevant technical skills to improve ATS matching.")

    if target_provided and missing_keywords:
        top_missing = ", ".join(missing_keywords[:8])
        suggestions.append(f"Include missing role keywords where truthful: {top_missing}.")

    if not suggestions:
        suggestions.append("Strong baseline resume. Fine-tune wording for the target role and add measurable results.")

    return suggestions


def analyze_resume(resume_text: str, target_job_description: str = "") -> Dict:
    sections = detect_sections(resume_text)
    skills = extract_skills(resume_text)
    signals = collect_signals(resume_text)

    matched_keywords: List[str] = []
    missing_keywords: List[str] = []
    overlap_ratio = 0.0
    target_provided = bool(target_job_description.strip())
    if target_provided:
        matched_keywords, missing_keywords, overlap_ratio = keyword_overlap(
            resume_text,
            target_job_description,
        )

    score, breakdown = compute_score(signals, sections, skills, overlap_ratio, target_provided)
    suggestions = build_suggestions(signals, sections, skills, missing_keywords, target_provided)

    return {
        "score": score,
        "score_breakdown": breakdown,
        "signals": {
            "word_count": signals.word_count,
            "email_found": signals.email_found,
            "phone_found": signals.phone_found,
            "linkedin_found": signals.linkedin_found,
            "github_found": signals.github_found,
            "bullet_line_count": signals.bullet_line_count,
            "action_verb_count": signals.action_verb_count,
            "quantified_achievement_found": signals.quantified_achievement_found,
        },
        "sections_found": sections,
        "skills_found": skills,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "keyword_overlap_pct": round(overlap_ratio * 100, 1),
        "suggestions": suggestions,
    }
