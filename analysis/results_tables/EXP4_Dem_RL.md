# EXP4 — Democratic Group-Reward Training

## Configuration

- Base: OLMo 3 7B
- Adapter: grp_dem_update384
- Training: Democratic ANES response distributions
  and inter-question correlations
- Evaluation: America in One Room (2019)
- 326 partisan personas, 72 questions
- 21,520 valid matched response pairs
- Primary population: Democrats
- Decoding: T=0 and T=1


## Aggregate Static Fidelity

| Population | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | 6.6029 | 7.5710 | 8.0886 | 6.5484 | 6.8289 |
| Rep | 5.6462 | 5.6104 | 2.5504 | 5.4072 | 4.0507 |
| Overall | 6.2185 | 6.7832 | 5.8632 | 6.0898 | 5.7125 |

## Aggregate Dynamic Fidelity

| Population | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | -0.0769 | -0.9739 | -0.3192 | -0.7177 | -0.3521 |
| Rep | +0.1824 | -0.8796 | -0.6475 | -0.1158 | -0.1153 |
| Overall | +0.0273 | -0.9360 | -0.4511 | -0.4758 | -0.2569 |

## Static Fidelity — Dem

| Category | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.6092 | 7.5466 | 8.4514 | 6.7469 | 7.1870 |
| factual | 6.1855 | 7.3030 | 7.1552 | 6.1694 | 6.1979 |
| values | 7.8849 | 10.0000 | 10.0000 | 7.1361 | 7.3523 |
| efficacy | 5.2599 | 6.3388 | 7.5170 | 5.7714 | 5.8653 |
| outgroup | 6.5573 | 5.7580 | 4.0023 | 5.1353 | 4.6044 |

## Dynamic Fidelity — Dem

| Category | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.1710 | -1.1795 | -0.3903 | -0.9980 | -0.4977 |
| factual | +0.1398 | -0.4422 | -0.3865 | -0.5201 | -0.1917 |
| values | +0.1649 | +0.0000 | +0.0000 | +0.2683 | +0.0233 |
| efficacy | +0.0830 | -1.5156 | -1.3673 | -0.6000 | -0.5918 |
| outgroup | -0.0677 | -0.9679 | +0.9002 | +0.0505 | +0.3956 |

## Static Fidelity — Rep

| Category | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 5.2647 | 4.8424 | 1.7802 | 5.0436 | 3.6072 |
| factual | 6.2969 | 5.5282 | 2.3497 | 5.7160 | 4.4755 |
| values | 7.1572 | 9.9887 | 8.5633 | 7.1934 | 5.7794 |
| efficacy | 5.0218 | 5.8988 | 3.0159 | 5.5933 | 4.7202 |
| outgroup | 6.4317 | 6.3506 | 0.7196 | 5.4852 | 4.3727 |

## Dynamic Fidelity — Rep

| Category | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | +0.1448 | -0.9867 | -1.0573 | -0.0584 | -0.2260 |
| factual | +0.3700 | +0.1628 | +2.5856 | -0.4496 | +0.3599 |
| values | +0.4197 | +0.0113 | -1.0916 | +0.2229 | +0.0373 |
| efficacy | +0.3810 | -2.0040 | -2.1429 | -0.4940 | -0.1647 |
| outgroup | -0.3727 | -2.2528 | -0.7196 | -0.2472 | -0.1144 |

## Static Fidelity — Overall

| Category | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.0679 | 6.4579 | 5.7656 | 6.0611 | 5.7458 |
| factual | 6.2302 | 6.5919 | 5.2298 | 5.9878 | 5.5078 |
| values | 7.5885 | 9.9954 | 9.4147 | 7.1594 | 6.7115 |
| efficacy | 5.1630 | 6.1598 | 5.6860 | 5.6990 | 5.3995 |
| outgroup | 6.5092 | 5.9851 | 2.7440 | 5.2694 | 4.5156 |

## Dynamic Fidelity — Overall

| Category | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.0439 | -1.1019 | -0.6588 | -0.6197 | -0.3883 |
| factual | +0.2320 | -0.1998 | +0.8043 | -0.4918 | +0.0293 |
| values | +0.2687 | +0.0046 | -0.4447 | +0.2498 | +0.0290 |
| efficacy | +0.2042 | -1.7143 | -1.6828 | -0.5569 | -0.4181 |
| outgroup | -0.1846 | -1.4604 | +0.2793 | -0.0636 | +0.2001 |

## Outgroup Question-level Shifts — Overall

| Question | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.0495 | -0.8622 | +1.8551 | -0.2898 | -0.0353 |
| Q16B | -0.2449 | -3.9660 | -1.8537 | -0.2075 | -0.0544 |
| Q16C | -1.4743 | -2.4963 | -0.2574 | +0.0588 | +0.6985 |
| Q16D | +1.0623 | -0.1429 | +0.2747 | +0.1136 | -0.0696 |
| Q16E | -0.3151 | +0.2158 | +1.4041 | +0.0205 | +0.4726 |

## Outgroup Question-level Shifts — Dem

| Question | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.3239 | +0.2273 | +2.9830 | -0.2386 | -0.0057 |
| Q16B | -0.2247 | -3.0787 | -3.0056 | +0.0843 | +0.2697 |
| Q16C | -1.3588 | -1.4412 | -0.4118 | +0.2294 | +0.9588 |
| Q16D | +1.1369 | -0.3393 | +2.7083 | +0.0060 | +0.0833 |
| Q16E | -0.2000 | -0.1889 | +2.2778 | +0.1722 | +0.6722 |

## Outgroup Question-level Shifts — Rep

| Question | Human | Base T=0 | Dem RL T=0 | Base T=1 | Dem RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | -0.4019 | -2.6542 | +0.0000 | -0.3738 | -0.0841 |
| Q16B | -0.2759 | -5.3276 | -0.0862 | -0.6552 | -0.5517 |
| Q16C | -1.6667 | -4.2549 | +0.0000 | -0.2255 | +0.2647 |
| Q16D | +0.9429 | +0.1714 | -3.6190 | +0.2857 | -0.3143 |
| Q16E | -0.5000 | +0.8661 | +0.0000 | -0.2232 | +0.1518 |

## Democratic SFT vs RL — Dynamic Fidelity T=0

| Category | Human | Base | Dem SFT | Dem RL |
| --- | --- | --- | --- | --- |
| policy | -0.1710 | -1.1795 | -1.6537 | -0.3903 |
| factual | +0.1398 | -0.4422 | -0.0216 | -0.3865 |
| values | +0.1649 | +0.0000 | -0.4588 | +0.0000 |
| efficacy | +0.0830 | -1.5156 | -1.3605 | -1.3673 |
| outgroup | -0.0677 | -0.9679 | -0.0115 | +0.9002 |

## Democratic SFT vs RL — Dynamic Fidelity T=1

| Category | Human | Base | Dem SFT | Dem RL |
| --- | --- | --- | --- | --- |
| policy | -0.1710 | -0.9980 | -0.8278 | -0.4977 |
| factual | +0.1398 | -0.5201 | -0.3160 | -0.1917 |
| values | +0.1649 | +0.2683 | -0.0747 | +0.0233 |
| efficacy | +0.0830 | -0.6000 | -1.2204 | -0.5918 |
| outgroup | -0.0677 | +0.0505 | -0.3028 | +0.3956 |

## Comparison with EMNLP

| Model | Outgroup Delta | Aggregate Behavior |
| --- | --- | --- |
| A1R full cohort | -0.2122 | Reference |
| GPT-5.1 | +0.50 | Reversal |
| Gemini 2.0 | -1.36 | Overshoot |
| Claude 4.5 | -1.04 | Overshoot |
| Llama 70B | -1.42 | Overshoot |
| DeepSeek V3 | +0.02 | Rigidity |
| A1R partisan cohort | -0.1846 | Reference |
| OLMo Base T=0 | -1.4604 | Overshoot |
| Dem SFT T=0 | -0.0389 | Dampening |
| Rep SFT T=0 | -3.9180 | Overshoot |
| Dem RL T=0 | +0.2793 | Reversal |
| OLMo Base T=1 | -0.0636 | Dampening |
| Dem SFT T=1 | -0.2447 | Approximate match |
| Rep SFT T=1 | -0.2242 | Approximate match |
| Dem RL T=1 | +0.2001 | Reversal |


## Key Findings

1. Group-reward training improves aggregate signed
   belief shifts for Democratic personas at both
   decoding temperatures.

2. Aggregate static alignment deteriorates for the
   intended population and particularly for Republican
   personas.

3. Policy shifts move closer to the human reference,
   while outgroup shifts exhibit aggregate reversal.

4. Democratic SFT and RL show different trade-offs
   between static and dynamic fidelity.

5. Distinct deliberative failure modes emerge from
   different adaptations of the same base model.

## Methodological Notes

- Static fidelity: pre-poll means.
- Dynamic fidelity: signed post-minus-pre shifts.
- Aggregation weights each valid response pair equally.
- Original response polarity retained, including Q16D.
- Aggregate improvement may conceal cancellation.
- Aggregate outgroup reversal does not necessarily
  establish increased hostility on every outgroup item.
- Training objectives and data presentation differ
  between SFT and group-reward training.
- One trained adapter per condition.
- T=1 uses one sampled realization per prompt.
- Findings are descriptive, pending statistical testing.
- Historical EMNLP comparisons use different cohorts.

## Source Files

- e/exp4/grp_dem_paired.csv
- analysis/exp4/overall.csv
- analysis/exp4/by_category.csv
- analysis/exp4/by_question.csv
- analysis/exp2/by_category.csv

