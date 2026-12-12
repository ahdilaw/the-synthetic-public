# EXP5 — Republican Group-Reward Training

## Configuration

- Base: OLMo 3 7B
- Adapter: grp_rep_update384
- Training: Republican ANES response distributions
  and inter-question correlations
- Evaluation: America in One Room (2019)
- 326 partisan personas, 72 questions
- 21,520 valid matched response pairs
- Primary population: Republicans
- Decoding: T=0 and T=1


## Aggregate Static Fidelity

| Population | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | 6.6029 | 7.5710 | 6.4853 | 6.5484 | 5.1415 |
| Rep | 5.6462 | 5.6104 | 5.3555 | 5.4072 | 4.9977 |
| Overall | 6.2185 | 6.7832 | 6.0313 | 6.0898 | 5.0837 |

## Aggregate Dynamic Fidelity

| Population | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | -0.0769 | -0.9739 | -2.1254 | -0.7177 | -0.3261 |
| Rep | +0.1824 | -0.8796 | -2.2972 | -0.1158 | -0.5048 |
| Overall | +0.0273 | -0.9360 | -2.1944 | -0.4758 | -0.3979 |

## Static Fidelity — Dem

| Category | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.6092 | 7.5466 | 6.7542 | 6.7469 | 5.1918 |
| factual | 6.1855 | 7.3030 | 5.0371 | 6.1694 | 4.8275 |
| values | 7.8849 | 10.0000 | 10.0000 | 7.1361 | 5.8935 |
| efficacy | 5.2599 | 6.3388 | 4.0680 | 5.7714 | 4.7007 |
| outgroup | 6.5573 | 5.7580 | 3.4461 | 5.1353 | 4.5046 |

## Dynamic Fidelity — Dem

| Category | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.1710 | -1.1795 | -2.2594 | -0.9980 | -0.3603 |
| factual | +0.1398 | -0.4422 | -1.2369 | -0.5201 | -0.2115 |
| values | +0.1649 | +0.0000 | -2.3095 | +0.2683 | -0.5156 |
| efficacy | +0.0830 | -1.5156 | -1.8095 | -0.6000 | -0.2871 |
| outgroup | -0.0677 | -0.9679 | -2.4828 | +0.0505 | +0.0356 |

## Static Fidelity — Rep

| Category | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 5.2647 | 4.8424 | 4.9120 | 5.0436 | 4.8398 |
| factual | 6.2969 | 5.5282 | 4.3571 | 5.7160 | 4.9158 |
| values | 7.1572 | 9.9887 | 10.0000 | 7.1934 | 6.2489 |
| efficacy | 5.0218 | 5.8988 | 4.4444 | 5.5933 | 4.9544 |
| outgroup | 6.4317 | 6.3506 | 5.2306 | 5.4852 | 4.8026 |

## Dynamic Fidelity — Rep

| Category | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | +0.1448 | -0.9867 | -2.1334 | -0.0584 | -0.5156 |
| factual | +0.3700 | +0.1628 | -2.2988 | -0.4496 | -0.5375 |
| values | +0.4197 | +0.0113 | -0.9163 | +0.2229 | -0.5260 |
| efficacy | +0.3810 | -2.0040 | -4.1270 | -0.4940 | -0.6706 |
| outgroup | -0.3727 | -2.2528 | -4.5480 | -0.2472 | -0.1384 |

## Static Fidelity — Overall

| Category | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.0679 | 6.4579 | 6.0125 | 6.0611 | 5.0501 |
| factual | 6.2302 | 6.5919 | 4.7646 | 5.9878 | 4.8629 |
| values | 7.5885 | 9.9954 | 10.0000 | 7.1594 | 6.0382 |
| efficacy | 5.1630 | 6.1598 | 4.2211 | 5.6990 | 4.8039 |
| outgroup | 6.5092 | 5.9851 | 4.1301 | 5.2694 | 4.6188 |

## Dynamic Fidelity — Overall

| Category | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.0439 | -1.1019 | -2.2087 | -0.6197 | -0.4228 |
| factual | +0.2320 | -0.1998 | -1.6623 | -0.4918 | -0.3421 |
| values | +0.2687 | +0.0046 | -1.7419 | +0.2498 | -0.5198 |
| efficacy | +0.2042 | -1.7143 | -2.7522 | -0.5569 | -0.4431 |
| outgroup | -0.1846 | -1.4604 | -3.2744 | -0.0636 | -0.0311 |

## Outgroup Question-level Shifts — Overall

| Question | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.0495 | -0.8622 | -4.5230 | -0.2898 | -0.4170 |
| Q16B | -0.2449 | -3.9660 | -4.1327 | -0.2075 | -0.0918 |
| Q16C | -1.4743 | -2.4963 | -1.3971 | +0.0588 | +0.7684 |
| Q16D | +1.0623 | -0.1429 | -3.6996 | +0.1136 | -0.0733 |
| Q16E | -0.3151 | +0.2158 | -2.5514 | +0.0205 | -0.3014 |

## Outgroup Question-level Shifts — Dem

| Question | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.3239 | +0.2273 | -3.8636 | -0.2386 | -0.5341 |
| Q16B | -0.2247 | -3.0787 | -3.7640 | +0.0843 | +0.2809 |
| Q16C | -1.3588 | -1.4412 | -1.1765 | +0.2294 | +0.9176 |
| Q16D | +1.1369 | -0.3393 | -3.0357 | +0.0060 | -0.0179 |
| Q16E | -0.2000 | -0.1889 | -0.5833 | +0.1722 | -0.4333 |

## Outgroup Question-level Shifts — Rep

| Question | Human | Base T=0 | Rep RL T=0 | Base T=1 | Rep RL T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | -0.4019 | -2.6542 | -5.6075 | -0.3738 | -0.2243 |
| Q16B | -0.2759 | -5.3276 | -4.6983 | -0.6552 | -0.6638 |
| Q16C | -1.6667 | -4.2549 | -1.7647 | -0.2255 | +0.5196 |
| Q16D | +0.9429 | +0.1714 | -4.7619 | +0.2857 | -0.1619 |
| Q16E | -0.5000 | +0.8661 | -5.7143 | -0.2232 | -0.0893 |

## Republican SFT vs RL — Dynamic Fidelity T=0

| Category | Human | Base | Rep SFT | Rep RL |
| --- | --- | --- | --- | --- |
| policy | +0.1448 | -0.9867 | -1.8391 | -2.1334 |
| factual | +0.3700 | +0.1628 | -0.0416 | -2.2988 |
| values | +0.4197 | +0.0113 | +0.0000 | -0.9163 |
| efficacy | +0.3810 | -2.0040 | -2.9762 | -4.1270 |
| outgroup | -0.3727 | -2.2528 | -3.2657 | -4.5480 |

## Republican SFT vs RL — Dynamic Fidelity T=1

| Category | Human | Base | Rep SFT | Rep RL |
| --- | --- | --- | --- | --- |
| policy | +0.1448 | -0.0584 | -0.6066 | -0.5156 |
| factual | +0.3700 | -0.4496 | -0.7419 | -0.5375 |
| values | +0.4197 | +0.2229 | -0.1719 | -0.5260 |
| efficacy | +0.3810 | -0.4940 | -0.7480 | -0.6706 |
| outgroup | -0.3727 | -0.2472 | -0.3358 | -0.1384 |


## Key Findings

1. Republican group-reward training does not improve
   aggregate static alignment for Republican personas
   relative to Base at either temperature.

2. Greedy decoding substantially amplifies negative
   belief shifts across both partisan populations.

3. Republican personas exhibit aggregate directional
   reversal in four of five question categories at
   both temperatures.

4. Stochastic decoding substantially reduces greedy
   overshoot, but intended-population aggregate
   dynamic fidelity remains worse than Base.

5. Democratic and Republican group-reward adapters
   exhibit asymmetric deliberative behavior.

## Preliminary Conclusion

Population-level response optimization does not
uniformly transfer to human-like belief revision.
The observed outcomes depend on the trained adapter,
evaluation population and decoding strategy.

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

- e/exp5/grp_rep_paired.csv
- analysis/exp5/overall.csv
- analysis/exp5/by_category.csv
- analysis/exp5/by_question.csv
- analysis/exp3/by_category.csv

