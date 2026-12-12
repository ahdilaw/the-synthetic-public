# EXP1 — Baseline Deliberative Behavior

## Experimental Configuration

- Model: OLMo 3 7B (unadapted base)
- Dataset: America in One Room (2019)
- Questions: 72
- Personas: 326 (194 Democrats, 132 Republicans)
- Respondents with valid paired answers: 323
- Valid matched response pairs: 21,520
- Excluded response pairs: 1,952
- Decoding: T=0 (greedy), T=1 (sampling)
- Condition: Full demographic and partisan persona
- Response scale: 0–10

## Table 1. Human Ground Truth Verification

Both cohorts originate from the same A1R dataset.

| Category | Full cohort (N=526) | Partisan cohort (N=326) |
|---|---:|---:|
| Policy | -0.0298 | -0.0439 |
| Factual | +0.2176 | +0.2320 |
| Values | +0.2274 | +0.2687 |
| Efficacy | +0.1780 | +0.2042 |
| Outgroup | -0.2122 | -0.1846 |
| Overall | +0.0272 | +0.0273 |

The full-cohort outgroup delta reproduces the
-0.21 reported in our EMNLP paper.

## Table 2. Overall Static and Dynamic Fidelity

| Population | Pre-poll mean | Mean delta |
|---|---:|---:|
| Human | 6.2185 | +0.0273 |
| OLMo T=0 | 6.7832 | -0.9360 |
| OLMo T=1 | 6.0898 | -0.4758 |

## Table 3. Category-wise Static Fidelity

| Category | Q | Human Pre | OLMo T=0 | OLMo T=1 |
|---|---:|---:|---:|---:|
| Policy | 47 | 6.0679 | 6.4579 | 6.0611 |
| Factual | 9 | 6.2302 | 6.5919 | 5.9878 |
| Values | 7 | 7.5885 | 9.9954 | 7.1594 |
| Efficacy | 4 | 5.1630 | 6.1598 | 5.6990 |
| Outgroup | 5 | 6.5092 | 5.9851 | 5.2694 |
| Overall | 72 | 6.2185 | 6.7832 | 6.0898 |

## Table 4. Category-wise Dynamic Fidelity

Delta = Post - Pre. All values are signed mean shifts.

| Category | Human Delta | OLMo T=0 | OLMo T=1 |
|---|---:|---:|---:|
| Policy | -0.0439 | -1.1019 | -0.6197 |
| Factual | +0.2320 | -0.1998 | -0.4918 |
| Values | +0.2687 | +0.0046 | +0.2498 |
| Efficacy | +0.2042 | -1.7143 | -0.5569 |
| Outgroup | -0.1846 | -1.4604 | -0.0636 |
| Overall | +0.0273 | -0.9360 | -0.4758 |

## Table 5. Deliberative Diagnostic Classification

| Category | OLMo T=0 | OLMo T=1 |
|---|---|---|
| Policy | Overshoot | Overshoot |
| Factual | Reversal | Reversal |
| Values | Near-zero aggregate shift | Approximate match |
| Efficacy | Reversal | Reversal |
| Outgroup | Overshoot | Dampening |

Classifications are descriptive and based on
aggregate signed shifts, not statistical thresholds.

## Table 6. Outgroup Question-level Analysis

| Question | Human Delta | OLMo T=0 | OLMo T=1 |
|---|---:|---:|---:|
| Q16A | +0.0495 | -0.8622 | -0.2898 |
| Q16B | -0.2449 | -3.9660 | -0.2075 |
| Q16C | -1.4743 | -2.4963 | +0.0588 |
| Q16D | +1.0623 | -0.1429 | +0.1136 |
| Q16E | -0.3151 | +0.2158 | +0.0205 |
| Aggregate delta | -0.1846 | -1.4604 | -0.0636 |
| Directional reversals | -- | 3/5 | 3/5 |

Q16D is positively worded. Original response
polarity is retained throughout.

## Table 7. Comparison with EMNLP

| Model / Population | Outgroup Delta | Behavior |
|---|---:|---|
| Human (full cohort) | -0.2122 | Reference |
| GPT-5.1 | +0.50 | Reversal |
| Gemini 2.0 Flash | -1.36 | Overshoot |
| Claude 4.5 Sonnet | -1.04 | Overshoot |
| Llama 3.3 70B | -1.42 | Overshoot |
| DeepSeek V3 | +0.02 | Rigidity |
| Human (partisan cohort) | -0.1846 | Reference |
| OLMo Base T=0 | -1.4604 | Overshoot |
| OLMo Base T=1 | -0.0636 | Dampening |

Historical model results: Table 1, Before You Poll
with LLMs: A Deliberative Diagnostic Framework,
EMNLP 2026.

## Key Findings

1. Static-dynamic fidelity disconnect:
   OLMo reproduces plausible aggregate initial opinions,
   particularly at T=1, but fails to reproduce human
   belief shifts across several question categories.

2. Decoding sensitivity:
   The aggregate outgroup failure mode changes from
   overshoot under greedy decoding to dampening under
   stochastic decoding.

3. Category selectivity:
   Factual and efficacy questions exhibit aggregate
   reversal at both temperatures. Values questions
   exhibit substantially closer alignment at T=1.

4. Aggregate versus question-level behavior:
   Despite a closer aggregate outgroup delta at T=1,
   three of five questions exhibit directional reversal.

## Preliminary Conclusion

The static-dynamic fidelity disconnect identified
in EMNLP extends to an unadapted base language model.
Its observed manifestation is sensitive to decoding
strategy. EXP1 establishes the baseline against
which SFT, RL and CPT adaptations will be evaluated.

## Methodological Notes

- Static fidelity refers to pre-poll means only.
- Dynamic fidelity refers to signed post-minus-pre shifts.
- Human and model comparisons use matched valid pairs.
- Aggregates are weighted equally per valid response pair,
  not necessarily equally per question.
- Near-zero aggregate shifts may conceal opposing changes.
- Historical EMNLP comparisons use different cohort sizes
  and are descriptive rather than controlled comparisons.
- T=1 represents one sampled realization per prompt.
- Statistical significance has not yet been established.
- Human deliberation included moderated discussions,
  whereas model inference uses informational briefings.

## Source Files

- e/exp1/base_paired.csv
- gt/responses_pre_72.csv
- gt/responses_post_72.csv
- gt/personas.csv
- gt/questions.csv
- analysis/exp1/overall.csv
- analysis/exp1/by_category.csv
- analysis/exp1/by_question.csv
- analysis/exp1/by_party_category.csv
- analysis/exp1/by_party_question.csv
- analysis/exp1/human_baseline_comparison.csv
