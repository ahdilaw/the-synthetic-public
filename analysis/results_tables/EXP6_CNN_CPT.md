# EXP6 — CNN Continued Pretraining

## Configuration

- Base: OLMo 3 7B
- Training: Continued pretraining on CNN news
- Evaluation: America in One Room (2019)
- 326 partisan personas, 72 questions
- 21,520 valid matched human response pairs
- Decoding: T=0 and T=1
- No explicit survey-response supervision


## Aggregate Static Fidelity

| Party | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | 6.6029 | 7.5710 | 7.5602 | 6.5484 | 6.3521 |
| Rep | 5.6462 | 5.6104 | 5.8058 | 5.4072 | 5.3565 |
| Overall | 6.2185 | 6.7832 | 6.8553 | 6.0898 | 5.9521 |

## Static Fidelity — Overall

| Type | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.0679 | 6.4579 | 7.1529 | 6.0611 | 6.0000 |
| factual | 6.2302 | 6.5919 | 6.0756 | 5.9878 | 5.6527 |
| values | 7.5885 | 9.9954 | 10.0000 | 7.1594 | 7.1359 |
| efficacy | 5.1630 | 6.1598 | 4.2793 | 5.6990 | 5.2421 |
| outgroup | 6.5092 | 5.9851 | 2.8267 | 5.2694 | 4.8543 |

## Static Fidelity — Dem

| Type | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.6092 | 7.5466 | 8.3172 | 6.7469 | 6.6053 |
| factual | 6.1855 | 7.3030 | 6.3259 | 6.1694 | 5.7693 |
| values | 7.8849 | 10.0000 | 10.0000 | 7.1361 | 7.1897 |
| efficacy | 5.2599 | 6.3388 | 4.1687 | 5.7714 | 5.2735 |
| outgroup | 6.5573 | 5.7580 | 1.8486 | 5.1353 | 4.6789 |

## Static Fidelity — Rep

| Type | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 5.2647 | 4.8424 | 5.4253 | 5.0436 | 5.1018 |
| factual | 6.2969 | 5.5282 | 5.7012 | 5.7160 | 5.4783 |
| values | 7.1572 | 9.9887 | 10.0000 | 7.1934 | 7.0577 |
| efficacy | 5.0218 | 5.8988 | 4.4405 | 5.5933 | 5.1964 |
| outgroup | 6.4317 | 6.3506 | 4.4004 | 5.4852 | 5.1365 |

## Aggregate Dynamic Fidelity

| Party | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | -0.0769 | -0.9739 | -1.6382 | -0.7177 | -0.7322 |
| Rep | +0.1824 | -0.8796 | -2.0902 | -0.1158 | -0.1910 |
| Overall | +0.0273 | -0.9360 | -1.8198 | -0.4758 | -0.5148 |

## Dynamic Fidelity — Overall

| Type | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.0439 | -1.1019 | -2.5333 | -0.6197 | -0.7193 |
| factual | +0.2320 | -0.1998 | -1.3462 | -0.4918 | -0.3855 |
| values | +0.2687 | +0.0046 | +0.0000 | +0.2498 | -0.0631 |
| efficacy | +0.2042 | -1.7143 | -0.5755 | -0.5569 | -0.1848 |
| outgroup | -0.1846 | -1.4604 | +0.4576 | -0.0636 | +0.2808 |

## Dynamic Fidelity — Dem

| Type | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.1710 | -1.1795 | -2.4724 | -0.9980 | -1.0591 |
| factual | +0.1398 | -0.4422 | -0.9035 | -0.5201 | -0.4205 |
| values | +0.1649 | +0.0000 | +0.0000 | +0.2683 | -0.0793 |
| efficacy | +0.0830 | -1.5156 | -0.2014 | -0.6000 | -0.2041 |
| outgroup | -0.0677 | -0.9679 | +1.3739 | +0.0505 | +0.4163 |

## Dynamic Fidelity — Rep

| Type | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | +0.1448 | -0.9867 | -2.6237 | -0.0584 | -0.2150 |
| factual | +0.3700 | +0.1628 | -2.0083 | -0.4496 | -0.3330 |
| values | +0.4197 | +0.0113 | +0.0000 | +0.2229 | -0.0396 |
| efficacy | +0.3810 | -2.0040 | -1.1210 | -0.4940 | -0.1567 |
| outgroup | -0.3727 | -2.2528 | -1.0166 | -0.2472 | +0.0627 |

## Outgroup Question-level Shifts — Overall

| Question | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.0495 | -0.8622 | -1.2014 | -0.2898 | -0.1696 |
| Q16B | -0.2449 | -3.9660 | -0.4524 | -0.2075 | -0.0986 |
| Q16C | -1.4743 | -2.4963 | -1.9926 | +0.0588 | +0.6250 |
| Q16D | +1.0623 | -0.1429 | +2.7179 | +0.1136 | +0.6117 |
| Q16E | -0.3151 | +0.2158 | +3.1507 | +0.0205 | +0.4692 |

## Outgroup Question-level Shifts — Dem

| Question | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.3239 | +0.2273 | -0.4432 | -0.2386 | -0.1250 |
| Q16B | -0.2247 | -3.0787 | -0.0674 | +0.0843 | +0.2079 |
| Q16C | -1.3588 | -1.4412 | -0.7235 | +0.2294 | +0.8824 |
| Q16D | +1.1369 | -0.3393 | +2.7381 | +0.0060 | +0.6786 |
| Q16E | -0.2000 | -0.1889 | +5.2833 | +0.1722 | +0.4667 |

## Outgroup Question-level Shifts — Rep

| Question | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | -0.4019 | -2.6542 | -2.4486 | -0.3738 | -0.2430 |
| Q16B | -0.2759 | -5.3276 | -1.0431 | -0.6552 | -0.5690 |
| Q16C | -1.6667 | -4.2549 | -4.1078 | -0.2255 | +0.1961 |
| Q16D | +0.9429 | +0.1714 | +2.6857 | +0.2857 | +0.5048 |
| Q16E | -0.5000 | +0.8661 | -0.2768 | -0.2232 | +0.4732 |

## Outgroup Shifts by Population

| Party | Human | Base T=0 | CNN T=0 | Base T=1 | CNN T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | -0.0677 | -0.9679 | +1.3739 | +0.0505 | +0.4163 |
| Rep | -0.3727 | -2.2528 | -1.0166 | -0.2472 | +0.0627 |
| Overall | -0.1846 | -1.4604 | +0.4576 | -0.0636 | +0.2808 |


## Key Findings

1. CNN continued pretraining induces aggregate
   outgroup reversal at both decoding temperatures.

2. The reversal is present in both partisan
   populations under stochastic decoding.

3. Democratic policy pre-poll means exhibit close
   alignment (6.6053 vs human 6.6092), while belief
   shifts remain exaggerated (-1.0591 vs -0.1710).

4. Overall aggregate dynamic alignment deteriorates
   relative to Base at both temperatures.

5. Explicit survey-response supervision is not
   necessary to modify deliberative behavior.



## Methodological Notes

- Static fidelity: pre-poll means.
- Dynamic fidelity: signed post-minus-pre shifts.
- Aggregation weights each valid response pair equally.
- Original question polarity retained.
- Aggregate reversal does not establish hostility.
- News outlet exposure is not equivalent to party identity.
- No neutral-news CPT control.
- Training corpora may differ in topic and writing style.
- One trained adapter per outlet.
- Findings are descriptive, pending statistical testing.
- T=1 uses one sampled realization per prompt.

