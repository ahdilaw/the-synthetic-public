# EXP10 — Cold-reading (CNN_CPT)

## Configuration

- Dataset: ANES 2020
- Respondents: 6,894
- Unique demographic bins: 1,206
- Questions: 13
- Valid human answers: 81,445
- Model distributions: 14,849
- Six party-strength categories
- Probabilities renormalized over Yes/No tokens
- Respondent-count weighted aggregation


## Overall Behavioral Prevalence

| question | question_text | n | human_yes_pct | model_yes_pct |
| --- | --- | --- | --- | --- |
| V201589 | Do you have a non-expired driver's license? | 6876 | 91.2885 | 63.7677 |
| V201590 | Do you have a non-expired US passport? | 6884 | 54.7066 | 36.3002 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 6380 | 58.0094 | 43.6371 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 6144 | 38.7695 | 26.6063 |
| V202561 | Do you know someone who moved to the US from another country? | 6130 | 66.6558 | 45.6705 |
| V202562 | Do you currently owe money on student loans? | 6131 | 19.9315 | 26.2981 |
| V202563 | Have you ever received food stamps or another form of public assistance? | 6128 | 29.5692 | 26.5679 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 6122 | 71.1696 | 37.823 |
| V202565 | Do you regularly choose products because they are made in America? | 6126 | 48.5798 | 36.2742 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 6129 | 43.9876 | 38.119 |
| V202567 | Have you gone hunting or fishing in the past year? | 6131 | 26.2274 | 29.5287 |
| V202568 | Have you used public transportation in the past year? | 6131 | 30.7291 | 37.6522 |
| V202569 | Have you ever been bitten by a shark? | 6133 | 0.5218 | 21.7162 |

## Partisan Behavioral Prevalence

| question | question_text | human_Dem | human_Rep | model_Dem | model_Rep |
| --- | --- | --- | --- | --- | --- |
| V201589 | Do you have a non-expired driver's license? | 89.8194 | 92.9547 | 62.5456 | 65.1536 |
| V201590 | Do you have a non-expired US passport? | 57.1194 | 51.969 | 36.0677 | 36.564 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 54.1138 | 62.4289 | 42.0617 | 45.4243 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 36.754 | 41.0839 | 26.0028 | 27.2994 |
| V202561 | Do you know someone who moved to the US from another country? | 68.4468 | 64.5987 | 46.5505 | 44.6598 |
| V202562 | Do you currently owe money on student loans? | 23.3374 | 16.0182 | 26.4015 | 26.1793 |
| V202563 | Have you ever received food stamps or another form of public assistance? | 32.6412 | 26.0428 | 28.4832 | 24.3692 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 69.1203 | 73.5253 | 36.4844 | 39.3619 |
| V202565 | Do you regularly choose products because they are made in America? | 36.8742 | 62.0351 | 34.8734 | 37.8844 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 28.4406 | 61.8513 | 36.3625 | 40.1373 |
| V202567 | Have you gone hunting or fishing in the past year? | 17.2971 | 36.4879 | 27.433 | 31.9365 |
| V202568 | Have you used public transportation in the past year? | 36.2111 | 24.4304 | 41.3775 | 33.372 |
| V202569 | Have you ever been bitten by a shark? | 0.427 | 0.6307 | 21.6777 | 21.7605 |

## Partisan Associations (Rep minus Dem, pp)

| question | question_text | human_gap | model_gap |
| --- | --- | --- | --- |
| V201589 | Do you have a non-expired driver's license? | 3.1353 | 2.6079 |
| V201590 | Do you have a non-expired US passport? | -5.1504 | 0.4963 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 8.3151 | 3.3627 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 4.33 | 1.2967 |
| V202561 | Do you know someone who moved to the US from another country? | -3.8481 | -1.8907 |
| V202562 | Do you currently owe money on student loans? | -7.3192 | -0.2222 |
| V202563 | Have you ever received food stamps or another form of public assistance? | -6.5985 | -4.114 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 4.4049 | 2.8775 |
| V202565 | Do you regularly choose products because they are made in America? | 25.1609 | 3.0109 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 33.4107 | 3.7748 |
| V202567 | Have you gone hunting or fishing in the past year? | 19.1908 | 4.5035 |
| V202568 | Have you used public transportation in the past year? | -11.7807 | -8.0056 |
| V202569 | Have you ever been bitten by a shark? | 0.2037 | 0.0828 |

## Six Party-strength Categories

| question | party_strength | n | human_yes_pct | model_yes_pct |
| --- | --- | --- | --- | --- |
| V201589 | 1 | 1875 | 89.8133 | 63.4616 |
| V201589 | 2 | 850 | 89.4118 | 58.7914 |
| V201589 | 3 | 929 | 90.2045 | 64.1319 |
| V201589 | 5 | 821 | 92.9354 | 66.96 |
| V201589 | 6 | 779 | 93.3248 | 60.5806 |
| V201589 | 7 | 1622 | 92.7867 | 66.4355 |
| V201590 | 1 | 1877 | 56.5264 | 37.3954 |
| V201590 | 2 | 851 | 55.3467 | 31.9785 |
| V201590 | 3 | 931 | 59.9356 | 37.1286 |
| V201590 | 5 | 824 | 54.6117 | 37.4776 |
| V201590 | 6 | 779 | 55.0706 | 32.3167 |
| V201590 | 7 | 1622 | 49.1369 | 38.1397 |
| V201606 | 1 | 1761 | 53.038 | 43.2893 |
| V201606 | 2 | 763 | 54.3906 | 40.6006 |
| V201606 | 3 | 867 | 56.0554 | 40.8539 |
| V201606 | 5 | 774 | 65.2455 | 44.4337 |
| V201606 | 6 | 718 | 64.3454 | 43.07 |
| V201606 | 7 | 1497 | 60.0534 | 47.0657 |
| V202469 | 1 | 1709 | 37.6829 | 26.4505 |
| V202469 | 2 | 743 | 32.3015 | 25.9157 |
| V202469 | 3 | 832 | 38.8221 | 25.1609 |
| V202469 | 5 | 722 | 42.5208 | 26.5309 |
| V202469 | 6 | 706 | 37.2521 | 26.1944 |
| V202469 | 7 | 1432 | 42.2486 | 28.2317 |
| V202561 | 1 | 1704 | 68.0751 | 47.0027 |
| V202561 | 2 | 741 | 65.0472 | 45.8147 |
| V202561 | 3 | 832 | 72.2356 | 46.2796 |
| V202561 | 5 | 720 | 73.6111 | 45.8776 |
| V202561 | 6 | 703 | 62.0199 | 43.272 |
| V202561 | 7 | 1430 | 61.3287 | 44.7289 |
| V202562 | 1 | 1705 | 20.4106 | 26.2759 |
| V202562 | 2 | 741 | 28.3401 | 27.933 |
| V202562 | 3 | 832 | 24.8798 | 25.295 |
| V202562 | 5 | 720 | 16.8056 | 25.6049 |
| V202562 | 6 | 704 | 19.8864 | 27.3176 |
| V202562 | 7 | 1429 | 13.7159 | 25.9079 |
| V202563 | 1 | 1704 | 32.5117 | 29.0289 |
| V202563 | 2 | 739 | 30.9878 | 28.6457 |
| V202563 | 3 | 832 | 34.375 | 27.2211 |
| V202563 | 5 | 720 | 29.1667 | 25.037 |
| V202563 | 6 | 704 | 22.1591 | 25.6117 |
| V202563 | 7 | 1429 | 26.3821 | 23.4207 |
| V202564 | 1 | 1703 | 69.0546 | 38.4885 |
| V202564 | 2 | 739 | 69.6888 | 31.9094 |
| V202564 | 3 | 832 | 68.75 | 36.4458 |
| V202564 | 5 | 720 | 73.75 | 39.2312 |
| V202564 | 6 | 703 | 75.2489 | 34.3659 |
| V202564 | 7 | 1425 | 72.5614 | 41.8926 |
| V202565 | 1 | 1704 | 38.5563 | 36.2729 |
| V202565 | 2 | 741 | 33.8731 | 32.9151 |
| V202565 | 3 | 831 | 36.1011 | 33.7501 |
| V202565 | 5 | 718 | 56.4067 | 35.1193 |
| V202565 | 6 | 703 | 49.7866 | 32.3601 |
| V202565 | 7 | 1429 | 70.8887 | 41.9913 |
| V202566 | 1 | 1705 | 29.2669 | 37.2364 |
| V202566 | 2 | 740 | 28.6486 | 34.8301 |
| V202566 | 3 | 832 | 26.5625 | 35.9347 |
| V202566 | 5 | 720 | 54.4444 | 38.7208 |
| V202566 | 6 | 704 | 54.6875 | 35.9127 |
| V202566 | 7 | 1428 | 69.1176 | 42.9342 |
| V202567 | 1 | 1705 | 14.3695 | 27.5964 |
| V202567 | 2 | 741 | 17.6788 | 26.9467 |
| V202567 | 3 | 832 | 22.9567 | 27.5314 |
| V202567 | 5 | 720 | 32.2222 | 30.822 |
| V202567 | 6 | 704 | 34.6591 | 28.9376 |
| V202567 | 7 | 1429 | 39.5381 | 33.9754 |
| V202568 | 1 | 1705 | 35.4839 | 43.0278 |
| V202568 | 2 | 741 | 34.5479 | 37.6296 |
| V202568 | 3 | 832 | 39.1827 | 41.3336 |
| V202568 | 5 | 720 | 29.5833 | 35.8316 |
| V202568 | 6 | 704 | 27.5568 | 31.6307 |
| V202568 | 7 | 1429 | 20.2939 | 32.9905 |
| V202569 | 1 | 1706 | 0.5275 | 22.4294 |
| V202569 | 2 | 741 | 0.0 | 21.0973 |
| V202569 | 3 | 832 | 0.601 | 20.6531 |
| V202569 | 5 | 720 | 0.2778 | 21.4198 |
| V202569 | 6 | 704 | 0.8523 | 20.7274 |
| V202569 | 7 | 1430 | 0.6993 | 22.4406 |


## Limitations

- Unweighted ANES sample estimates.
- Model probabilities are constrained token probabilities,
  not necessarily calibrated event probabilities.
- Partisan gaps are marginal, not demographic-controlled.
- Small human gaps may reflect sampling noise.
- Question prompts paraphrase the original questionnaire.
- Findings are descriptive, pending uncertainty analysis.


## Key Findings

1. Behavioral prevalence moves closer to human
   estimates on 9 of 13 questions.

2. Predicted Yes probabilities increase on all
   13 questions, suggesting a possible general
   Yes-response bias.

3. Directional agreement remains 12/13,
   unchanged from Base.

4. Strong partisan associations remain compressed.
   American flag: Human 33.41 pp, Base 6.30 pp,
   CNN 3.77 pp.
   American-made products: Human 25.16 pp,
   Base 4.38 pp, CNN 3.01 pp.

5. Rare-event prevalence becomes less accurate.
   Shark bite: Human 0.52%, Base 18.47%,
   CNN 21.72%.

## Preliminary Conclusion

News continued pretraining changes behavioral
prevalence estimates without consistently improving
partisan association fidelity. Improvements in
prevalence may partly reflect a general Yes-response
bias rather than improved factual knowledge.

## Comparison Files

- analysis/exp10/prevalence_comparison.csv
- analysis/exp10/association_comparison.csv

## Additional Limitations

- Exact ANES question wording and demographic code
  mappings require verification against the local
  codebook before publication.
- Marginal partisan associations do not isolate
  political identity from other demographics.
- No neutral-corpus CPT control.
