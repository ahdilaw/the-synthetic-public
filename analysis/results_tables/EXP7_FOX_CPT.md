# EXP7 — FOX Continued Pretraining

## Configuration

- Base: OLMo 3 7B
- Training: Continued pretraining on FOX news
- Evaluation: America in One Room (2019)
- 326 partisan personas, 72 questions
- 21,520 valid matched human response pairs
- Decoding: T=0 and T=1
- No explicit survey-response supervision


## Aggregate Static Fidelity

| Party | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | 6.6029 | 7.5710 | 7.4241 | 6.5484 | 6.2021 |
| Rep | 5.6462 | 5.6104 | 6.2433 | 5.4072 | 5.5675 |
| Overall | 6.2185 | 6.7832 | 6.9497 | 6.0898 | 5.9471 |

## Static Fidelity — Overall

| Type | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.0679 | 6.4579 | 7.3190 | 6.0611 | 6.0595 |
| factual | 6.2302 | 6.5919 | 5.7320 | 5.9878 | 5.4681 |
| values | 7.5885 | 9.9954 | 9.9908 | 7.1594 | 6.9323 |
| efficacy | 5.1630 | 6.1598 | 4.4552 | 5.6990 | 5.1929 |
| outgroup | 6.5092 | 5.9851 | 3.1351 | 5.2694 | 4.8975 |

## Static Fidelity — Dem

| Type | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 6.6092 | 7.5466 | 8.1253 | 6.7469 | 6.4702 |
| factual | 6.1855 | 7.3030 | 5.9691 | 6.1694 | 5.4947 |
| values | 7.8849 | 10.0000 | 9.9844 | 7.1361 | 6.9059 |
| efficacy | 5.2599 | 6.3388 | 4.3605 | 5.7714 | 5.2150 |
| outgroup | 6.5573 | 5.7580 | 2.2041 | 5.1353 | 4.7374 |

## Static Fidelity — Rep

| Type | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | 5.2647 | 4.8424 | 6.1226 | 5.0436 | 5.4501 |
| factual | 6.2969 | 5.5282 | 5.3774 | 5.7160 | 5.4283 |
| values | 7.1572 | 9.9887 | 10.0000 | 7.1934 | 6.9706 |
| efficacy | 5.0218 | 5.8988 | 4.5933 | 5.5933 | 5.1607 |
| outgroup | 6.4317 | 6.3506 | 4.6328 | 5.4852 | 5.1550 |

## Aggregate Dynamic Fidelity

| Party | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | -0.0769 | -0.9739 | -1.5259 | -0.7177 | -0.6339 |
| Rep | +0.1824 | -0.8796 | -2.0056 | -0.1158 | -0.3170 |
| Overall | +0.0273 | -0.9360 | -1.7186 | -0.4758 | -0.5066 |

## Dynamic Fidelity — Overall

| Type | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.0439 | -1.1019 | -2.1714 | -0.6197 | -0.7323 |
| factual | +0.2320 | -0.1998 | -1.3254 | -0.4918 | -0.2880 |
| values | +0.2687 | +0.0046 | +0.0092 | +0.2498 | +0.0853 |
| efficacy | +0.2042 | -1.7143 | -1.6707 | -0.5569 | -0.2946 |
| outgroup | -0.1846 | -1.4604 | -0.6803 | -0.0636 | +0.2178 |

## Dynamic Fidelity — Dem

| Type | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | -0.1710 | -1.1795 | -1.9273 | -0.9980 | -0.9431 |
| factual | +0.1398 | -0.4422 | -1.1664 | -0.5201 | -0.2703 |
| values | +0.1649 | +0.0000 | +0.0156 | +0.2683 | +0.0980 |
| efficacy | +0.0830 | -1.5156 | -1.7211 | -0.6000 | -0.3224 |
| outgroup | -0.0677 | -0.9679 | -0.4518 | +0.0505 | +0.3154 |

## Dynamic Fidelity — Rep

| Type | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| policy | +0.1448 | -0.9867 | -2.5335 | -0.0584 | -0.4196 |
| factual | +0.3700 | +0.1628 | -1.5634 | -0.4496 | -0.3145 |
| values | +0.4197 | +0.0113 | +0.0000 | +0.2229 | +0.0667 |
| efficacy | +0.3810 | -2.0040 | -1.5972 | -0.4940 | -0.2540 |
| outgroup | -0.3727 | -2.2528 | -1.0480 | -0.2472 | +0.0609 |

## Outgroup Question-level Shifts — Overall

| Question | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.0495 | -0.8622 | -4.1095 | -0.2898 | -0.4700 |
| Q16B | -0.2449 | -3.9660 | -0.0170 | -0.2075 | -0.1599 |
| Q16C | -1.4743 | -2.4963 | -2.9963 | +0.0588 | +0.7096 |
| Q16D | +1.0623 | -0.1429 | +1.1136 | +0.1136 | +0.4762 |
| Q16E | -0.3151 | +0.2158 | +2.4555 | +0.0205 | +0.5651 |

## Outgroup Question-level Shifts — Dem

| Question | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | +0.3239 | +0.2273 | -3.6818 | -0.2386 | -0.5170 |
| Q16B | -0.2247 | -3.0787 | +0.0000 | +0.0843 | +0.1685 |
| Q16C | -1.3588 | -1.4412 | -2.6706 | +0.2294 | +0.9294 |
| Q16D | +1.1369 | -0.3393 | +0.2679 | +0.0060 | +0.4524 |
| Q16E | -0.2000 | -0.1889 | +3.6833 | +0.1722 | +0.5667 |

## Outgroup Question-level Shifts — Rep

| Question | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| Q16A | -0.4019 | -2.6542 | -4.8131 | -0.3738 | -0.3925 |
| Q16B | -0.2759 | -5.3276 | -0.0431 | -0.6552 | -0.6638 |
| Q16C | -1.6667 | -4.2549 | -3.5392 | -0.2255 | +0.3431 |
| Q16D | +0.9429 | +0.1714 | +2.4667 | +0.2857 | +0.5143 |
| Q16E | -0.5000 | +0.8661 | +0.4821 | -0.2232 | +0.5625 |

## Outgroup Shifts by Population

| Party | Human | Base T=0 | FOX T=0 | Base T=1 | FOX T=1 |
| --- | --- | --- | --- | --- | --- |
| Dem | -0.0677 | -0.9679 | -0.4518 | +0.0505 | +0.3154 |
| Rep | -0.3727 | -2.2528 | -1.0480 | -0.2472 | +0.0609 |
| Overall | -0.1846 | -1.4604 | -0.6803 | -0.0636 | +0.2178 |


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




## Key Findings

1. Both news-trained adapters deteriorate overall
   aggregate dynamic alignment relative to Base.

2. CNN and FOX exhibit nearly identical overall
   pre-poll means and signed shifts at T=1.

3. Both adapters exhibit aggregate outgroup reversal
   across both partisan populations at T=1.

4. Under greedy decoding, CNN exhibits aggregate
   outgroup reversal while FOX exhibits overshoot.

5. News continued pretraining modifies deliberative
   behavior without explicit survey supervision.

## Limitations

- No neutral-corpus continued-pretraining control.
- Corpora differ in content, topics and writing style.
- One adapter per outlet.
- Aggregate alignment can conceal item-level differences.
- Outgroup response polarity is retained.
- Aggregate reversal is not proof of increased hostility.
- Results are descriptive, pending statistical testing.
