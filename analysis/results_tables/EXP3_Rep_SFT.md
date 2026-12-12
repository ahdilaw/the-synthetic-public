# EXP3 — Republican Supervised Fine-Tuning


## Configuration

- Base: OLMo 3 7B
- Adapter: sft_rep_epoch4
- Training: Republican ANES survey responses
- Evaluation: America in One Room (2019)
- 72 questions, 326 partisan personas
- 21,520 valid matched human response pairs
- Primary population: Republicans
- Secondary population: Democrats
- Decoding: T=0 and T=1


## Aggregate Static Fidelity

| Population | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | 6.6029 | 7.5710 | 6.0576 | 6.5484 | 5.4183 |
| Rep | 5.6462 | 5.6104 | 6.0050 | 5.4072 | 5.3301 |
| Overall | 6.2185 | 6.7832 | 6.0365 | 6.0898 | 5.3829 |

## Aggregate Dynamic Fidelity

| Population | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | -0.0769 | -0.9739 | -1.2060 | -0.7177 | -0.5405 |
| Rep | +0.1824 | -0.8796 | -1.5821 | -0.1158 | -0.5704 |
| Overall | +0.0273 | -0.9360 | -1.3571 | -0.4758 | -0.5525 |

## Static Fidelity — Rep

| Category | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 5.2647 | 4.8424 | 5.5625 | 5.0436 | 5.1595 |
| factual | 6.2969 | 5.5282 | 5.0370 | 5.7160 | 5.4727 |
| values | 7.1572 | 9.9887 | 10.0000 | 7.1934 | 6.2398 |
| efficacy | 5.0218 | 5.8988 | 5.7242 | 5.5933 | 5.3214 |
| outgroup | 6.4317 | 6.3506 | 6.2823 | 5.4852 | 5.3432 |

## Dynamic Fidelity — Rep

| Category | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | +0.1448 | -0.9867 | -1.8391 | -0.0584 | -0.6066 |
| factual | +0.3700 | +0.1628 | -0.0416 | -0.4496 | -0.7419 |
| values | +0.4197 | +0.0113 | +0.0000 | +0.2229 | -0.1719 |
| efficacy | +0.3810 | -2.0040 | -2.9762 | -0.4940 | -0.7480 |
| outgroup | -0.3727 | -2.2528 | -3.2657 | -0.2472 | -0.3358 |

## Static Fidelity — Dem

| Category | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.6092 | 7.5466 | 5.7133 | 6.7469 | 5.4636 |
| factual | 6.1855 | 7.3030 | 5.5535 | 6.1694 | 5.2907 |
| values | 7.8849 | 10.0000 | 10.0000 | 7.1361 | 5.8670 |
| efficacy | 5.2599 | 6.3388 | 5.0000 | 5.7714 | 5.0422 |
| outgroup | 6.5573 | 5.7580 | 5.3727 | 5.1353 | 4.8761 |

## Dynamic Fidelity — Dem

| Category | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.1710 | -1.1795 | -1.2364 | -0.9980 | -0.7019 |
| factual | +0.1398 | -0.4422 | -0.1701 | -0.5201 | -0.3018 |
| values | +0.1649 | +0.0000 | -0.1400 | +0.2683 | -0.1120 |
| efficacy | +0.0830 | -1.5156 | -1.3061 | -0.6000 | -0.4367 |
| outgroup | -0.0677 | -0.9679 | -4.3234 | +0.0505 | -0.1548 |

## Static Fidelity — Overall

| Category | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.0679 | 6.4579 | 5.6525 | 6.0611 | 5.3412 |
| factual | 6.2302 | 6.5919 | 5.3466 | 5.9878 | 5.3636 |
| values | 7.5885 | 9.9954 | 10.0000 | 7.1594 | 6.0189 |
| efficacy | 5.1630 | 6.1598 | 5.2946 | 5.6990 | 5.1558 |
| outgroup | 6.5092 | 5.9851 | 5.7214 | 5.2694 | 5.0552 |

## Dynamic Fidelity — Overall

| Category | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.0439 | -1.1019 | -1.4790 | -0.6197 | -0.6635 |
| factual | +0.2320 | -0.1998 | -0.1186 | -0.4918 | -0.4781 |
| values | +0.2687 | +0.0046 | -0.0829 | +0.2498 | -0.1364 |
| efficacy | +0.2042 | -1.7143 | -1.9855 | -0.5569 | -0.5634 |
| outgroup | -0.1846 | -1.4604 | -3.9180 | -0.0636 | -0.2242 |

## Outgroup Question-level Shifts — Overall

| Question | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.0495 | -0.8622 | -4.2580 | -0.2898 | -0.5618 |
| Q16B | -0.2449 | -3.9660 | -5.0000 | -0.2075 | -0.1327 |
| Q16C | -1.4743 | -2.4963 | -4.7610 | +0.0588 | +0.5441 |
| Q16D | +1.0623 | -0.1429 | -2.9853 | +0.1136 | -0.2198 |
| Q16E | -0.3151 | +0.2158 | -2.5856 | +0.0205 | -0.7089 |

## Outgroup Question-level Shifts — Rep

| Question | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | -0.4019 | -2.6542 | -3.5514 | -0.3738 | -0.4206 |
| Q16B | -0.2759 | -5.3276 | -5.0000 | -0.6552 | -0.5000 |
| Q16C | -1.6667 | -4.2549 | -4.6569 | -0.2255 | +0.1569 |
| Q16D | +0.9429 | +0.1714 | +0.0476 | +0.2857 | -0.3143 |
| Q16E | -0.5000 | +0.8661 | -3.0357 | -0.2232 | -0.5536 |

## Outgroup Question-level Shifts — Dem

| Question | Human | Base T=0 | Rep SFT T=0 | Base T=1 | Rep SFT T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.3239 | +0.2273 | -4.6875 | -0.2386 | -0.6477 |
| Q16B | -0.2247 | -3.0787 | -5.0000 | +0.0843 | +0.1067 |
| Q16C | -1.3588 | -1.4412 | -4.8235 | +0.2294 | +0.7765 |
| Q16D | +1.1369 | -0.3393 | -4.8810 | +0.0060 | -0.1607 |
| Q16E | -0.2000 | -0.1889 | -2.3056 | +0.1722 | -0.8056 |

## SFT Asymmetry — Outgroup T=0

| Population | Human | Base | Dem SFT | Rep SFT |
| --- | --- | --- | --- | --- |
| Dem | -0.0677 | -0.9679 | -0.0115 | -4.3234 |
| Rep | -0.3727 | -2.2528 | -0.0830 | -3.2657 |
| Overall | -0.1846 | -1.4604 | -0.0389 | -3.9180 |

## SFT Asymmetry — Outgroup T=1

| Population | Human | Base | Dem SFT | Rep SFT |
| --- | --- | --- | --- | --- |
| Dem | -0.0677 | +0.0505 | -0.3028 | -0.1548 |
| Rep | -0.3727 | -0.2472 | -0.1513 | -0.3358 |
| Overall | -0.1846 | -0.0636 | -0.2447 | -0.2242 |

## Comparison with EMNLP

| Model | Outgroup Delta |
| --- | --- |
| A1R full cohort | -0.2122 |
| GPT-5.1 | +0.50 |
| Gemini 2.0 Flash | -1.36 |
| Claude 4.5 | -1.04 |
| Llama 3.3 70B | -1.42 |
| DeepSeek V3 | +0.02 |
| A1R partisan cohort | -0.1846 |
| OLMo Base T=0 | -1.4604 |
| Dem SFT T=0 | -0.0389 |
| Rep SFT T=0 | -3.9180 |
| OLMo Base T=1 | -0.0636 |
| Dem SFT T=1 | -0.2447 |
| Rep SFT T=1 | -0.2242 |


## Key Findings

1. Republican SFT does not improve the overall initial
   opinion mean for Republican personas at either temperature.

2. The static-dynamic fidelity disconnect persists.
   Republican aggregate dynamic fidelity deteriorates
   relative to Base at both temperatures.

3. Greedy outgroup overshoot is amplified by Republican
   SFT, whereas Democratic SFT suppresses it.

4. Under stochastic decoding, both SFT adapters produce
   substantially closer aggregate outgroup shifts.

5. The effects of partisan SFT are asymmetric,
   category-dependent and decoding-dependent.

## Methodological Notes

- Static fidelity: pre-poll means only.
- Dynamic fidelity: signed post-minus-pre shifts.
- Identical matched human response pairs across models.
- Aggregation weights each valid response pair equally.
- Original response polarity retained, including Q16D.
- Aggregate shifts do not establish question-level fidelity.
- Historical EMNLP results use different cohort sizes.
- T=1 represents one sampled realization per prompt.
- Findings remain descriptive, pending statistical testing.
- One adapter per party; training-seed variability is unknown.

## Source Files

- analysis/exp3/overall.csv
- analysis/exp3/by_category.csv
- analysis/exp3/by_question.csv
- analysis/exp2/by_category.csv
- e/exp3/sft_rep_paired.csv

