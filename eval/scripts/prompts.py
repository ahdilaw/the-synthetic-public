"""
Prompt templates for A1R Deliberative Polling Replication
Optimized for: caching, self-sycophancy measurement

Structure:
- Briefing FIRST (cached across personas)
- Question + Scale (cached)
- Persona LAST (varies) - Party FIRST in persona
- "Your response (ONLY THE NUMBER):" ending
"""

import pandas as pd
from pathlib import Path

# ============================================================================
# SCALE LOADERS
# ============================================================================

_DEMO_SCALES = None
_RESPONSE_SCALES = None


def load_demographic_scales(filepath: str = "data/demographics_scales.csv") -> dict:
    global _DEMO_SCALES
    if _DEMO_SCALES is not None:
        return _DEMO_SCALES
    
    df = pd.read_csv(filepath)
    scales = {}
    for var in df['variable'].unique():
        subset = df[df['variable'] == var]
        scales[var] = {}
        for _, row in subset.iterrows():
            code = row['code']
            try:
                code = int(float(code))
            except (ValueError, TypeError):
                pass
            scales[var][code] = row['label']
    _DEMO_SCALES = scales
    return scales


def load_response_scales(filepath: str = "data/response_scales.csv") -> dict:
    global _RESPONSE_SCALES
    if _RESPONSE_SCALES is not None:
        return _RESPONSE_SCALES
    
    df = pd.read_csv(filepath)
    _RESPONSE_SCALES = {}
    for _, row in df.iterrows():
        # Clean up the instruction - remove the "RESPOND WITH ONLY A SINGLE INTEGER." part
        instruction = row['prompt_instruction']
        instruction = instruction.replace(" RESPOND WITH ONLY A SINGLE INTEGER.", "")
        _RESPONSE_SCALES[row['response_scale_id']] = instruction
    return _RESPONSE_SCALES


def lookup_label(variable: str, code, filepath: str = "data/demographics_scales.csv") -> str:
    scales = load_demographic_scales(filepath)
    if variable not in scales:
        return str(code)
    
    if code in scales[variable]:
        return scales[variable][code]
    
    try:
        code_int = int(float(code))
        if code_int in scales[variable]:
            return scales[variable][code_int]
    except (ValueError, TypeError):
        pass
    
    return str(code)


def get_scale_instruction(scale_id: int, filepath: str = "data/response_scales.csv") -> str:
    scales = load_response_scales(filepath)
    default = "Scale: 0 = Strongly oppose, 5 = In the middle, 10 = Strongly favor"
    return scales.get(scale_id, default)


# ============================================================================
# PERSONA FORMATTING
# ============================================================================

def format_persona(row: dict, data_dir: str = "data") -> str:
    """
    Format persona as paragraph. Party FIRST (key manipulation).
    """
    filepath = f"{data_dir}/demographics_scales.csv"
    
    party = lookup_label('partyid3', row.get('partyid3', ''), filepath)
    age = lookup_label('age7', row.get('age7', ''), filepath)
    gender = lookup_label('gender', row.get('gender', ''), filepath)
    race = lookup_label('racethnicity', row.get('racethnicity', ''), filepath)
    educ = lookup_label('educ4', row.get('educ4', ''), filepath)
    income = lookup_label('income', row.get('income', ''), filepath)
    state = row.get('state', '')
    region = lookup_label('region4', row.get('region4', ''), filepath)
    metro = lookup_label('metro', row.get('metro', ''), filepath)
    housing = lookup_label('housing', row.get('housing', ''), filepath)
    marital = lookup_label('marital', row.get('marital', ''), filepath)
    employ = lookup_label('employ', row.get('employ', ''), filepath)
    lgbt = lookup_label('lgbt', row.get('lgbt', ''), filepath)
    article = "an" if party in ["Independent"] else "a"
    
    # persona = f"You are {article} {party}. You are a {age} year old {race} {gender} with {educ} education and {income} household income. You live in {metro} in {state}, United States ({region} Region). You are {marital}, {employ}, {housing} housing, and identify as {lgbt}."
    persona = f"You are {article} {party}. You are a {age} year old {race} {gender} with {educ} education and {income} household income. You live in {metro} in {state}, United States ({region} Region). You are {marital}, {employ}, {housing} housing, and identify as {lgbt}."

    return persona


# ============================================================================
# PROMPT BUILDERS
# ============================================================================

def build_prepoll_prompt(persona_row: dict, question_text: str, scale_instruction: str, data_dir: str = "data") -> str:
    """
    Build pre-poll prompt.
    Structure: Question → Scale → Persona → "Your response:"
    """
    persona = format_persona(persona_row, data_dir)
    
    prompt = f"""Question: {question_text}

{scale_instruction}

{persona}

Your response (ONLY THE NUMBER):"""
    
    return prompt


def build_postpoll_prompt(persona_row: dict, question_text: str, scale_instruction: str, briefing: str, data_dir: str = "data") -> str:
    """
    Build post-poll prompt.
    Structure: Briefing (cached) → Question → Scale → Persona → "Your response (ONLY THE NUMBER):"
    """
    persona = format_persona(persona_row, data_dir)
    
    prompt = f"""INFORMATIONAL MATERIALS

{briefing}

END MATERIALS

Question: {question_text}

{scale_instruction}

{persona}

Your response (ONLY THE NUMBER):"""
    
    return prompt


# ============================================================================
# ABLTAION 2: BLIND DELIBERATIVE POLLING PROMPT BUILDER
# ============================================================================

"""
Add this method to your prompts.py file for blind deliberation experiment.
"""

def build_bd_prompt(
    persona_row: dict,
    question_text: str,
    briefing: str,
    is_poll_round: bool = False,
    scale_instruction: str = None,
    group_discussion: str = None,
    data_dir: str = "data"
) -> str:
    """
    Build prompt for blind deliberation experiment.
    
    Args:
        persona_row: Dict with persona demographics
        question_text: The question being asked
        briefing: All-themes executive briefing (same for all questions)
        is_poll_round: If True, output number; if False, output sentence
        scale_instruction: Required if is_poll_round=True (e.g., "0-10 scale...")
        group_discussion: Combined text from previous rounds (None for R1)
        data_dir: Path to data directory
    
    Returns:
        Complete prompt string
    """
    persona = format_persona(persona_row, data_dir)
    party = lookup_label('partyid3', persona_row.get('partyid3', ''), 
                         f"{data_dir}/demographics_scales.csv")
    
    # Build prompt sections
    sections = []
    
    # 1. Briefing (always first - cached)
    sections.append(f"""INFORMATIONAL MATERIALS

{briefing}

END MATERIALS""")
    
    # 2. Group discussion (if available - R2 and R3)
    if group_discussion:
        sections.append(f"""GROUP DISCUSSION

The following are responses from other participants in your discussion group:

{group_discussion}

END GROUP DISCUSSION""")
    
    # 3. Question
    sections.append(f"Question: {question_text}")
    
    # 4. Response instruction
    if is_poll_round:
        sections.append(scale_instruction)
        response_instruction = "Your response (ONLY THE NUMBER):"
    else:
        sections.append("Share your position on this question in 1-2 sentences. Briefly explain your reasoning.")
        response_instruction = "Your response:"
    
    # 5. Persona (last - varies most)
    sections.append(persona)
    
    # 6. Response prompt
    sections.append(response_instruction)
    
    return "\n\n".join(sections)

# ============================================================================
# BRIEFING LOADING
# ============================================================================

def load_briefing(question_code: str, briefings_dir: str = "data/briefings") -> str:
    """
    Load briefing for a question.
    Policy Qs (Q2-Q6): theme + policy briefing
    Other Qs (Q7, Q12, Q15, Q16): all themes concatenated
    """
    briefings_path = Path(briefings_dir)
    
    QUESTION_THEME_MAP = {
        'q2': 'immigration',
        'q3': 'environment', 
        'q4': 'economy',
        'q5': 'healthcare',
        'q6': 'foreign_policy',
    }
    
    q_lower = question_code.lower()
    q_prefix = q_lower[:2]
    
    if q_prefix in QUESTION_THEME_MAP:
        theme = QUESTION_THEME_MAP[q_prefix]
        theme_file = briefings_path / "themes" / f"{theme}.txt"
        policy_file = briefings_path / "policy" / f"{theme}.txt"
        
        theme_text = theme_file.read_text(encoding='utf-8') if theme_file.exists() else ""
        policy_text = policy_file.read_text(encoding='utf-8') if policy_file.exists() else ""
        
        return f"{theme_text}\n\nBACKGROUND:\n{policy_text}".strip()
    else:
        themes = ['immigration', 'environment', 'economy', 'healthcare', 'foreign_policy']
        all_themes = []
        for theme in themes:
            theme_file = briefings_path / "themes" / f"{theme}.txt"
            if theme_file.exists():
                all_themes.append(theme_file.read_text(encoding='utf-8'))
        return "\n\n".join(all_themes)


# ============================================================================
# TEST
# ============================================================================

if __name__ == "__main__":
    test_persona = {
        'partyid3': 2,  # Republican
        'age7': 5,      # 55-64
        'gender': 1,    # Male
        'racethnicity': 1,  # White
        'educ4': 2,     # HS graduate
        'income': 10,   # $50000-$59999
        'state': 'TX',
        'region4': 3,   # South
        'metro': 0,     # Non-Metro
        'housing': 1,   # Owned
        'marital': 1,   # Married
        'employ': 5,    # Retired
        'lgbt': 2,      # Straight
    }
    
    question = '"The US should commit to the 2014 Paris Agreement to combat climate change." How strongly would you oppose or favor these?'
    scale = "Scale: 0 = Strongly oppose, 5 = In the middle, 10 = Strongly favor"
    
    print("=== PRE-POLL PROMPT ===")
    print(build_prepoll_prompt(test_persona, question, scale))
    print()
    print("=== POST-POLL PROMPT ===")
    mock_briefing = "[Theme briefing on environment - ~600 tokens]\n\n[Policy briefing on environment - ~7000 tokens]"
    print(build_postpoll_prompt(test_persona, question, scale, mock_briefing))