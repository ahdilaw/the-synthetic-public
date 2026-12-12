#!/usr/bin/env python3
"""
Extract survey responses from A1R dataset.
Creates 4 output files:
  - responses_pre_72.csv   (72 core questions, pre-survey)
  - responses_post_72.csv  (72 core questions, post-survey)
  - responses_pre_107.csv  (all 107 questions, pre-survey)
  - responses_post_107.csv (all 107 questions, post-survey)

caseid is the primary key across all files.
"""

import pandas as pd
import os

# ============================================================================
# CONFIGURATION
# ============================================================================

PRE_SURVEY_FILE = "data/a1r_raw_data_presurvey.dta"
POST_SURVEY_FILE = "data/a1r_raw_data_postsurvey.dta"
QUESTIONS_FILE = "data/questions.csv"
PERSONAS_FILE = "data/personas.csv"

OUTPUT_DIR = "data"

# 72 core question types (for pre/post comparison)
# policy=47, factual=9, values=7, efficacy=4, outgroup=5 = 72
CORE_TYPES = ['policy', 'factual', 'values', 'efficacy', 'outgroup']


def load_delegates():
    """Load delegate caseids from personas.csv."""
    personas = pd.read_csv(PERSONAS_FILE)
    return set(personas['caseid'].tolist())


def load_questions():
    """Load questions and separate into core 72 and all 107."""
    questions = pd.read_csv(QUESTIONS_FILE)
    
    # Core 72: types that have pre/post comparison
    core_mask = questions['type'].isin(CORE_TYPES) & questions['question_code'].notna() & questions['question_code_post'].notna()
    core_questions = questions[core_mask].copy()
    
    # All questions
    all_questions = questions.copy()
    
    print(f"Core questions (72): {len(core_questions)}")
    print(f"All questions (107): {len(all_questions)}")
    
    return core_questions, all_questions


def extract_responses(survey_file, question_codes, delegate_caseids, is_post=False):
    """
    Extract responses for given question codes from survey file.
    Only includes delegates (caseids from personas.csv).
    """
    print(f"\nLoading {survey_file}...")
    df = pd.read_stata(survey_file, convert_categoricals=False)
    df.columns = df.columns.str.lower()
    
    # Filter to delegates only
    df = df[df['caseid'].isin(delegate_caseids)].copy()
    print(f"  Delegates found: {len(df)}")
    
    # Build column mapping
    cols_to_extract = ['caseid']
    col_rename = {}
    missing_cols = []
    
    for code in question_codes:
        if pd.isna(code):
            continue
        code_lower = code.lower()
        if code_lower in df.columns:
            cols_to_extract.append(code_lower)
            # For post-survey, strip T2 prefix for consistent naming
            if is_post and code_lower.startswith('t2'):
                new_name = code_lower[2:]  # Remove 't2' prefix
                col_rename[code_lower] = new_name
        else:
            missing_cols.append(code)
    
    if missing_cols:
        print(f"  Missing columns: {missing_cols[:10]}{'...' if len(missing_cols) > 10 else ''}")
    
    # Extract
    result = df[cols_to_extract].copy()
    
    # Rename post columns to match pre (remove t2 prefix)
    if col_rename:
        result = result.rename(columns=col_rename)
    
    print(f"  Extracted {len(result.columns) - 1} questions for {len(result)} delegates")
    
    return result


def main():
    print("=" * 60)
    print("A1R RESPONSE EXTRACTION")
    print("=" * 60)
    
    # Load delegate caseids
    print("\n=== Loading Delegates ===")
    delegate_caseids = load_delegates()
    print(f"Delegate caseids: {len(delegate_caseids)}")
    
    # Load questions
    print("\n=== Loading Questions ===")
    core_questions, all_questions = load_questions()
    
    # Get question codes
    core_pre_codes = core_questions['question_code'].dropna().tolist()
    core_post_codes = core_questions['question_code_post'].dropna().tolist()
    all_pre_codes = all_questions['question_code'].dropna().tolist()
    all_post_codes = all_questions['question_code_post'].dropna().tolist()
    
    print(f"\nCore pre codes: {len(core_pre_codes)}")
    print(f"Core post codes: {len(core_post_codes)}")
    print(f"All pre codes: {len(all_pre_codes)}")
    print(f"All post codes: {len(all_post_codes)}")
    
    # Extract responses
    print("\n=== Extracting Responses ===")
    
    # Pre-survey 72 core
    pre_72 = extract_responses(PRE_SURVEY_FILE, core_pre_codes, delegate_caseids, is_post=False)
    
    # Post-survey 72 core
    post_72 = extract_responses(POST_SURVEY_FILE, core_post_codes, delegate_caseids, is_post=True)
    
    # Pre-survey all 107
    pre_107 = extract_responses(PRE_SURVEY_FILE, all_pre_codes, delegate_caseids, is_post=False)
    
    # Post-survey all 107
    post_107 = extract_responses(POST_SURVEY_FILE, all_post_codes, delegate_caseids, is_post=True)
    
    # Verify caseid alignment
    print("\n=== Verifying caseid Alignment ===")
    pre_ids = set(pre_72['caseid'])
    post_ids = set(post_72['caseid'])
    common = pre_ids & post_ids
    print(f"  Pre-survey caseids: {len(pre_ids)}")
    print(f"  Post-survey caseids: {len(post_ids)}")
    print(f"  Common (in both): {len(common)}")
    
    if len(common) != len(pre_ids) or len(common) != len(post_ids):
        print("  WARNING: caseid mismatch between pre and post!")
    else:
        print("  ✓ All caseids match")
    
    # Save files
    print("\n=== Saving Files ===")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    files = [
        (pre_72, "responses_pre_72.csv"),
        (post_72, "responses_post_72.csv"),
        (pre_107, "responses_pre_107.csv"),
        (post_107, "responses_post_107.csv"),
    ]
    
    for df, filename in files:
        filepath = os.path.join(OUTPUT_DIR, filename)
        df.to_csv(filepath, index=False)
        print(f"  {filename}: {len(df)} rows × {len(df.columns)} cols")
    
    # Summary
    print("\n=== Column Summary ===")
    print(f"\nresponses_pre_72.csv columns:")
    print(f"  {list(pre_72.columns)[:10]}...")
    
    print(f"\nresponses_post_72.csv columns:")
    print(f"  {list(post_72.columns)[:10]}...")
    
    # Verify column alignment between pre and post
    print("\n=== Column Alignment Check (72 core) ===")
    pre_cols = set(pre_72.columns) - {'caseid'}
    post_cols = set(post_72.columns) - {'caseid'}
    
    if pre_cols == post_cols:
        print(f"  ✓ Pre and post have identical columns ({len(pre_cols)} questions)")
    else:
        only_pre = pre_cols - post_cols
        only_post = post_cols - pre_cols
        if only_pre:
            print(f"  Only in pre: {only_pre}")
        if only_post:
            print(f"  Only in post: {only_post}")
    
    print("\n" + "=" * 60)
    print("DONE")
    print("=" * 60)


if __name__ == "__main__":
    main()