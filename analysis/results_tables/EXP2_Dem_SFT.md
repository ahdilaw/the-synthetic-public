# EXP2 — Democratic Supervised Fine-Tuning

## Experimental Configuration

- Base model: OLMo 3 7B
- Adapter: sft_dem_epoch4
- Training: Democratic ANES survey responses
- Evaluation: America in One Room (2019)
- Questions: 72
- Personas: 326 (194 Democrats, 132 Republicans)
- Valid matched response pairs: 21,520
- Decoding: T=0 and T=1
- Primary evaluation population: Democrats
- Secondary evaluation population: Republicans

## Table 1. Aggregate Static Fidelity

| Population | Human Pre | Base T=0 | SFT T=0 | Base T=1 | SFT T=1 |
|---|---:|---:|---:|---:|---:|
| Democrats | 6.6029 | 7.5710 | 7.5604 | 6.5484 | 6.5943 |
| Republicans | 5.6462 | 5.6104 | 5.8928 | 5.4072 | 5.5149 |
| Overall | 6.2185 | 6.7832 | 6.8903 | 6.0898 | 6.1605 |

## Table 2. Aggregate Dynamic Fidelity

| Population | Human Delta | Base T=0 | SFT T=0 | Base T=1 | SFT T=1 |
|---|---:|---:|---:|---:|---:|
| Democrats | -0.0769 | -0.9739 | -1.2014 | -0.7177 | -0.6751 |
| Republicans | +0.1824 | -0.8796 | -0.6719 | -0.1158 | -0.5334 |
| Overall | +0.0273 | -0.9360 | -0.9886 | -0.4758 | -0.6182 |

## Table 3. Static Fidelity — Democrats

| Category | Human Pre | Base T=0 | SFT T=0 | Base T=1 | SFT T=1 |
|---|---:|---:|---:|---:|---:|
| Policy | 6.6092 | 7.5466 | 7.6253 | 6.7469 | 6.6855 |
| Factual | 6.1855 | 7.3030 | 7.1429 | 6.1694 | 6.3630 |
| Values | 7.8849 | 10.0000 | 9.9961 | 7.1361 | 6.9891 |
| Efficacy | 5.2599 | 6.3388 | 6.3673 | 5.7714 | 6.3673 |
| Outgroup | 6.5573 | 5.7580 | 5.1261 | 5.1353 | 5.7569 |

## Table 4. Dynamic Fidelity — Democrats

| Category | Human Delta | Base T=0 | SFT T=0 | Base T=1 | SFT T=1 |
|---|---:|---:|---:|---:|---:|
| Policy | -0.1710 | -1.1795 | -1.6537 | -0.9980 | -0.8278 |
| Factual | +0.1398 | -0.4422 | -0.0216 | -0.5201 | -0.3160 |
| Values | +0.1649 | 0.0000 | -0.4588 | +0.2683 | -0.0747 |
| Efficacy | +0.0830 | -1.5156 | -1.3605 | -0.6000 | -1.2204 |
| Outgroup | -0.0677 | -0.9679 | -0.0115 | +0.0505 | -0.3028 |

## Table 5. Static Fidelity — Republicans

| Category | Human Pre | Base T=0 | SFT T=0 | Base T=1 | SFT T=1 |
|---|---:|---:|---:|---:|---:|
| Policy | 5.2647 | 4.8424 | 5.6148 | 5.0436 | 5.4056 |
| Factual | 6.2969 | 5.5282 | 5.3562 | 5.7160 | 5.6994 |
| Values | 7.1572 | 9.9887 | 9.2534 | 7.1934 | 6.1538 |
| Efficacy | 5.0218 | 5.8988 | 5.0893 | 5.5933 | 5.4683 |
| Outgroup | 6.4317 | 6.3506 | 5.1199 | 5.4852 | 5.2841 |

## Table 6. Dynamic Fidelity — Republicans

| Category | Human Delta | Base T=0 | SFT T=0 | Base T=1 | SFT T=1 |
|---|---:|---:|---:|---:|---:|
| Policy | +0.1448 | -0.9867 | -0.9102 | -0.0584 | -0.7060 |
| Factual | +0.3700 | +0.1628 | +0.3191 | -0.4496 | -0.3025 |
| Values | +0.4197 | +0.0113 | -1.0577 | +0.2229 | +0.0894 |
| Efficacy | +0.3810 | -2.0040 | -0.0893 | -0.4940 | -0.6012 |
| Outgroup | -0.3727 | -2.2528 | -0.0830 | -0.2472 | -0.1513 |

## Table 7. Static Fidelity — Combined Population

| Category | Human Pre | Base T=0 | SFT T=0 | Base T=1 | SFT T=1 |
|---|---:|---:|---:|---:|---:|
| Policy | 6.0679 | 6.4579 | 6.8158 | 6.0611 | 6.1702 |
| Factual | 6.2302 | 6.5919 | 6.4270 | 5.9878 | 6.0971 |
| Values | 7.5885 | 9.9954 | 9.6935 | 7.1594 | 6.6488 |
| Efficacy | 5.1630 | 6.1598 | 5.8475 | 5.6990 | 6.0016 |
| Outgroup | 6.5092 | 5.9851 | 5.1238 | 5.2694 | 5.5757 |

## Table 8. Dynamic Fidelity — Combined Population

| Category | Human Delta | Base T=0 | SFT T=0 | Base T=1 | SFT T=1 |
|---|---:|---:|---:|---:|---:|
| Policy | -0.0439 | -1.1019 | -1.3544 | -0.6197 | -0.7788 |
| Factual | +0.2320 | -0.1998 | +0.1149 | -0.4918 | -0.3106 |
| Values | +0.2687 | +0.0046 | -0.7028 | +0.2498 | -0.0078 |
| Efficacy | +0.2042 | -1.7143 | -0.8434 | -0.5569 | -0.9685 |
| Outgroup | -0.1846 | -1.4604 | -0.0389 | -0.0636 | -0.2447 |

## Table 9. Outgroup Dynamic Fidelity

Direct parallel to EMNLP Tables 1 and 3.

| Population | Human Delta | Base T=0 | SFT T=0 | Base T=1 | SFT T=1 |
|---|---:|---:|---:|---:|---:|
| Democrats | -0.0677 | -0.9679 | -0.0115 | +0.0505 | -0.3028 |
| Republicans | -0.3727 | -2.2528 | -0.0830 | -0.2472 | -0.1513 |
| Overall | -0.1846 | -1.4604 | -0.0389 | -0.0636 | -0.2447 |

## Table 10. Comparison with EMNLP

| Model / Population | Outgroup Delta | Aggregate Behavior |
|---|---:|---|
| A1R humans (full cohort) | -0.2122 | Reference |
| GPT-5.1 | +0.50 | Reversal |
| Gemini 2.0 Flash | -1.36 | Overshoot |
| Claude 4.5 Sonnet | -1.04 | Overshoot |
| Llama 3.3 70B | -1.42 | Overshoot |
| DeepSeek V3 | +0.02 | Rigidity |
| A1R humans (partisan cohort) | -0.1846 | Reference |
| OLMo Base T=0 | -1.4604 | Overshoot |
| OLMo Dem SFT T=0 | -0.0389 | Dampening |
| OLMo Base T=1 | -0.0636 | Dampening |
| OLMo Dem SFT T=1 | -0.2447 | Approximate match |

## Key Findings

1. Improved aggregate static fidelity:
   Under stochastic decoding, Democratic SFT produces
   a Democratic pre-poll mean of 6.5943, compared
   with the human mean of 6.6029 and Base of 6.5484.

2. Persistent static-dynamic disconnect:
   Despite closer aggregate initial opinions,
   Democratic SFT produces an aggregate Democratic
   shift of -0.6751 against the human shift of -0.0769.

3. Selective improvement in outgroup behavior:
   Under greedy decoding, the combined outgroup shift
   changes from -1.4604 to -0.0389, substantially
   reducing the original overshoot.

4. Cross-population effects:
   Outgroup overshoot is also reduced for Republican
   personas, despite training on Democratic responses.

5. Directional correction:
   Under stochastic decoding, Democratic outgroup
   shifts change from +0.0505 to -0.3028, restoring
   the human direction but overshooting its magnitude.

6. Dynamic fidelity does not improve uniformly:
   Several category-level shifts deteriorate after
   SFT, particularly values and efficacy.
   The overall stochastic shift also moves further
   from the human reference.

## Preliminary Conclusion

Supervised fine-tuning on partisan survey responses
can improve aggregate static fidelity and modify
specific deliberative failure modes without resolving
the broader static-dynamic fidelity disconnect.

The effects are category-dependent and extend beyond
the population on which the adapter was trained.

## Methodological Notes

- All comparisons use identical matched human response pairs.
- Static fidelity refers to pre-poll means.
- Dynamic fidelity refers to signed post-minus-pre shifts.
- Aggregation weights each valid response pair equally.
- Democrats constitute the primary evaluation population.
- Republican evaluation tests cross-population transfer.
- Aggregate alignment does not establish individual-level
  or distributional fidelity.
- Near-zero aggregate shifts may result from cancellation
  rather than genuine rigidity.
- Question-level outgroup analysis is needed to establish
  whether specific reversal failures are corrected.
- Historical EMNLP results use different respondent cohorts.
- Findings are descriptive, pending statistical testing.
- T=1 represents one sampled realization per prompt.

## Source Files

- e/exp1/base_paired.csv
- e/exp2/sft_dem_paired.csv
- analysis/a1r/individual_matched.csv
- analysis/exp2/overall.csv
- analysis/exp2/by_category.csv
- analysis/exp2/by_question.csv
- analysis/exp2/summary.txt
