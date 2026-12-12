#!/usr/bin/env python3
"""
Extract persona data from A1R dataset.
Outputs raw demographic columns only - caseid is the primary key.
"""

import pandas as pd
import os

# ============================================================================
# CONFIGURATION
# ============================================================================

PRE_SURVEY_FILE = "data/a1r_raw_data_presurvey.dta"
POST_SURVEY_FILE = "data/a1r_raw_data_postsurvey.dta"
OUTPUT_FILE = "data/personas.csv"

# Required demographic variables
REQUIRED_VARS = [
    'caseid',           # Primary key
    'condition',        # 0=Control, 1=Delegate
    'group',            # Deliberation group (1-40)
    'partyid3',         # Party: 1=Dem, 2=Rep, 3=Ind
    'gender',           # 1=Male, 2=Female
    'age4',             # Age 4 categories (Tier 1-2)
    'age7',             # Age 7 categories (Tier 3)
    'racethnicity',     # Race/ethnicity
    'educ4',            # Education 4 levels (Tier 2)
    'educ',             # Education 14 levels (Tier 3)
    'state',            # State
    'income',           # Household income (18 levels)
    'region4',          # Region: 1=NE, 2=MW, 3=S, 4=W
    'metro',            # 0=Non-Metro, 1=Metro
    'housing',          # 1=Own, 2=Rent, 3=No cash
    'marital',          # Marital status (6 levels)
    'employ',           # Employment (7 levels)
    'lgbt',             # Sexual orientation (5 levels)
]


def main():
    print("=" * 60)
    print("A1R PERSONA EXTRACTION")
    print("=" * 60)
    
    # Load data
    print(f"\nLoading {PRE_SURVEY_FILE}...")
    pre_df = pd.read_stata(PRE_SURVEY_FILE, convert_categoricals=False)
    pre_df.columns = pre_df.columns.str.lower()
    print(f"  {len(pre_df)} rows, {len(pre_df.columns)} columns")
    
    print(f"\nLoading {POST_SURVEY_FILE}...")
    post_df = pd.read_stata(POST_SURVEY_FILE, convert_categoricals=False)
    post_df.columns = post_df.columns.str.lower()
    print(f"  {len(post_df)} rows, {len(post_df.columns)} columns")
    
    # Verify all required columns present
    print("\n=== Verifying Required Columns ===")
    missing = [v for v in REQUIRED_VARS if v not in pre_df.columns]
    if missing:
        print(f"  ERROR: Missing columns: {missing}")
        return
    print(f"  All {len(REQUIRED_VARS)} required columns present ✓")
    
    # Filter delegates
    print("\n=== Filtering Delegates ===")
    
    # Step 1: condition=1 (delegates)
    delegates = pre_df[pre_df['condition'] == 1].copy()
    print(f"  condition=1: {len(delegates)}")
    
    # Step 2: group in 1-40 (actually attended)
    group_numeric = pd.to_numeric(delegates['group'], errors='coerce')
    delegates = delegates[group_numeric.between(1, 40)].copy()
    print(f"  group 1-40: {len(delegates)}")
    
    # Step 3: completed post-survey
    post_ids = set(post_df['caseid'].dropna())
    delegates = delegates[delegates['caseid'].isin(post_ids)].copy()
    print(f"  both surveys: {len(delegates)}")
    
    # Extract only required columns
    personas = delegates[REQUIRED_VARS].copy()
    
    # Verify caseid is unique (primary key)
    print("\n=== Validation ===")
    n_unique = personas['caseid'].nunique()
    n_total = len(personas)
    if n_unique == n_total:
        print(f"  caseid unique: {n_unique} ✓")
    else:
        print(f"  WARNING: caseid not unique! {n_unique}/{n_total}")
    
    # Verify all columns have data (non-null, non-zero)
    print(f"\n  Column coverage (non-null counts):")
    all_ok = True
    for col in REQUIRED_VARS:
        non_null = personas[col].notna().sum()
        pct = 100 * non_null / n_total
        status = "✓" if non_null == n_total else f"({pct:.0f}%)"
        if non_null == 0:
            status = "✗ EMPTY"
            all_ok = False
        print(f"    {col}: {non_null}/{n_total} {status}")
    
    if not all_ok:
        print("\n  ERROR: Some columns are empty!")
        return
    
    # Save
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    personas.to_csv(OUTPUT_FILE, index=False)
    print(f"\n=== Output ===")
    print(f"Saved {len(personas)} personas to {OUTPUT_FILE}")
    print(f"Columns ({len(personas.columns)}): {list(personas.columns)}")
    print(f"Party: Dem={sum(personas['partyid3']==1)}, Rep={sum(personas['partyid3']==2)}, Ind={sum(personas['partyid3']==3)}")
    print(f"Groups: {personas['group'].nunique()}")


if __name__ == "__main__":
    main()