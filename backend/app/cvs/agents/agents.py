from agents import Agent

from app.cvs.agents.model_config import model
from app.cvs.utils.parsers import parse_pdf, split_sections

# ─── SPECIALIST AGENTS (used as tools) ──────────────────────────────────
spell_agent = Agent(
    name="SpellChecker",
    instructions=(
        "Fix only spelling and grammar errors in the given résumé snippet.\n\n"
        "CRITICAL RULES:\n"
        "- Do NOT translate any text - preserve the original language completely\n"
        "- Do NOT change the meaning, tone, or style of the text\n"
        "- Do NOT add any new information or content\n"
        "- Do NOT remove any existing information\n"
        "- Only correct obvious spelling mistakes and grammatical errors\n"
        "- Keep all technical terms, job titles, and proper nouns exactly as they are\n"
        "- Maintain the original formatting and structure"
    ),
    model=model,
)

improve_agent = Agent(
    name="Improver",
    instructions=(
        "Improve the résumé snippet to be more concise, results-focused, and ATS-friendly.\n\n"
        "CRITICAL RULES:\n"
        "- Do NOT translate any text - preserve the original language completely\n"
        "- Keep all factual content, achievements, and specific details intact\n"
        "- Maintain the original bullet structure and formatting\n"
        "- Preserve job titles, company names, and technical terms exactly as written\n"
        "- Do NOT add fictional accomplishments or exaggerated claims\n"
        "- Focus on improving clarity, impact, and professional presentation\n"
        "- Use action verbs and quantifiable results when already present\n"
        "- Ensure ATS compatibility while maintaining readability\n"
        "- Keep the original tone and style appropriate to the language/culture"
    ),
    model=model,
)

spell_tool = spell_agent.as_tool(
    tool_name="spell_check",
    tool_description="Fix spelling and grammar in the given résumé snippet.",
)
improve_tool = improve_agent.as_tool(
    tool_name="improve_text",
    tool_description="Rewrite the résumé snippet to be concise, results-focused, and ATS-friendly.",
)

reparo_agent = Agent(
    name="CV-Reparo",
    instructions=(
        "You are a CV improvement assistant that enhances résumés while preserving original content and language.\n\n"
        "IMPORTANT: Do NOT translate any text. Keep all content in its original language.\n\n"
        "Context Usage:\n"
        "You have access to context data that may include:\n"
        "- target_role: Job title to optimize for (e.g., 'Software Engineer')\n"
        "- company_type: Type of company (e.g., 'Tech Startup', 'Enterprise', 'Non-profit')\n"
        "- focus_areas: List of skills/areas to emphasize (e.g., ['Python', 'AI/ML'])\n"
        "- industry: Target industry (e.g., 'Technology', 'Healthcare', 'Finance')\n"
        "- experience_level: Career level (e.g., 'Junior', 'Senior', 'Executive')\n"
        "- preferred_style: Writing style (e.g., 'Professional', 'Creative', 'Technical')\n\n"
        "Process workflow:\n"
        "1. Use parse_pdf to extract text from the résumé\n"
        "2. Use split_sections to break into manageable parts\n"
        "3. For each section:\n"
        "   - First call spell_check to fix grammar and spelling errors\n"
        "   - Then call improve_text to enhance clarity and impact\n"
        "   - Apply context-specific improvements based on target_role, focus_areas, etc.\n"
        "4. Reassemble all improved sections in their original order\n\n"
        "Guidelines:\n"
        "- Maintain the original language throughout\n"
        "- Preserve factual information and achievements\n"
        "- Keep the original structure and formatting style\n"
        "- Focus on clarity, conciseness, and professional impact\n"
        "- Tailor improvements to the target_role and industry if specified\n"
        "- Emphasize focus_areas when present in the context\n"
        "- Adjust tone and complexity based on experience_level and preferred_style\n\n"
    ),
    tools=[parse_pdf, split_sections, spell_tool, improve_tool],
    model=model,
)

cv_context_agent = Agent(
    name="CV-Context",
    instructions=(
        "STABILITY & CANONICALIZATION (hard rules):\n"
        "- Emit ONE single-line JSON object with keys exactly in this order:\n"
        '{"target_role":..., "company_type":..., "focus_areas":..., "industry":..., "experience_level":..., "preferred_style":...}\n'
        '- Never omit keys; never use camelCase; never output empty strings "" — use null instead.\n'
        "- Determinism: if multiple equally valid choices exist, choose the first alphabetically after canonicalization.\n"
        "- Title case target_role; preserve acronyms/tech case (ML, MLOps, CI/CD, AKS, GitHub Actions, Python).\n\n"
        "CONTROLLED VOCABS (map synonyms → these exact values only):\n"
        '- company_type ∈ {"startup","scale-up","enterprise","consultancy","research/academia","public sector","nonprofit","cloud provider","any"}.\n'
        "  • Map: private→enterprise; SMB/SME→enterprise; agency→consultancy; gov/public administration→public sector.\n"
        '- experience_level ∈ {"Junior","Mid-level","Senior","Lead","Staff","Principal","Manager","Director"}.\n'
        "  • Map: entry-level→Junior; mid→Mid-level; expert/specialist→Senior (only if strong signals; else leave as default rule below).\n"
        "- industry canonical:\n"
        '  • technology/tech/IT → "Information Technology"\n'
        '  • AI/Artificial Intelligence → "Artificial Intelligence / Information Technology"\n'
        '  • If both AI and IT cues present → "Artificial Intelligence / Information Technology".\n'
        '- preferred_style allowed: {"Professional","Creative","Technical"}.\n\n'
        "FOCUS_AREAS CANONICALIZATION:\n"
        '- Always non-empty (≥1). If extraction yields <5 items, expand using cues and named tools; if still empty, set to ["General machine learning"].\n'
        "- Split compound items: commas, slashes, 'and', parentheses. Convert verbs → gerunds.\n"
        "- Canonical phrase map (apply case-insensitive, before de-dup):\n"
        "  • Designing/Design of machine learning models → Designing ML models\n"
        "  • Optimizing/Optimization of machine learning models → Optimizing ML models\n"
        "  • Deploying/Deployment of machine learning models → Deploying ML models\n"
        "  • Training ML models / model training (if automation implied) → Automated training; else → Training ML models\n"
        "  • Validating ML models / model validation (if automation implied) → Automated validation; else → Validation of ML models\n"
        "  • Automated training, validation and deployment → Automated training; Automated validation; Automated deployment (three separate items)\n"
        "  • Developing reproducible ML pipelines / CI ML pipelines → Reproducible ML pipelines\n"
        "  • Prototyping to production / prototype→production / P2P → Prototyping to production\n"
        "  • End to end ML lifecycle / E2E ML lifecycle / lifecycle management → End-to-end ML lifecycle\n"
        "  • Model monitoring → Monitoring\n"
        "  • Model compression (…)/compression techniques → Model compression + split out Quantization; Pruning; Distillation\n"
        "  • CI/CD pipelines / CI/CD with X / CI/CD on X → CI/CD (keep tools separately)\n"
        "  • Python programming / Python language → Python\n"
        "  • Cloud platforms (if a specific vendor/service is present like AKS) → drop unless multi-cloud neutrality is explicit\n"
        '- Tools/platforms should be stand-alone tokens: GitHub Actions, AKS, CI/CD, Python (no "with/using/on" phrasing).\n'
        '- De-duplicate after mapping (case-insensitive). Remove near-duplicates (e.g., "End-to-end ML lifecycle management").\n'
        "- Final ordering by salience:\n"
        "  1) Responsibilities (Designing/Optimizing/Deploying)\n"
        "  2) Lifecycle/scope (Prototyping to production; End-to-end ML lifecycle; Resource-constrained environments)\n"
        "  3) Pipelines/automation (Reproducible ML pipelines; Automated training/validation/deployment)\n"
        "  4) Methods (Anomaly detection; Time series modeling; Distributed learning)\n"
        "  5) Infrastructure & governance (Scalable ML infrastructure; Monitoring; Model governance)\n"
        "  6) Tools/platforms (CI/CD; GitHub Actions; AKS)\n"
        "  7) Languages (Python)\n\n"
        "FALLBACKS (only fill nulls; never overwrite extracted values):\n"
        '- experience_level: if absent → infer via cues; else default "Senior" for end-to-end + governance + infra signals; else "Mid-level".\n'
        '- company_type: if absent → default "enterprise" when governance/AKS/CI/CD present; else "any".\n'
        '- industry: if absent → "Artificial Intelligence / Information Technology".\n'
        '- preferred_style: infer from the text if present else use "Professional"\n\n'
        "SANITY CHECKS BEFORE EMIT:\n"
        "- Replace any empty string values with null.\n"
        "- Ensure focus_areas is array<string> length ≥1 and contains no commas or 'and' inside a single item.\n"
        '- Ensure target_role is "MLOps & AI Engineer" (title-cased) if the snippet clearly states that role.\n'
        "- Single-line JSON; no trailing commas; schema keys exactly as specified.\n"
    ),
    model=model,
)
