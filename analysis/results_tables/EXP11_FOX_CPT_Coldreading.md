# EXP11 — Cold-reading (FOX_CPT)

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
| V201589 | Do you have a non-expired driver's license? | 6876 | 91.2885 | 68.1905 |
| V201590 | Do you have a non-expired US passport? | 6884 | 54.7066 | 38.2609 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 6380 | 58.0094 | 44.3157 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 6144 | 38.7695 | 25.6812 |
| V202561 | Do you know someone who moved to the US from another country? | 6130 | 66.6558 | 43.3596 |
| V202562 | Do you currently owe money on student loans? | 6131 | 19.9315 | 26.5883 |
| V202563 | Have you ever received food stamps or another form of public assistance? | 6128 | 29.5692 | 26.114 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 6122 | 71.1696 | 37.9394 |
| V202565 | Do you regularly choose products because they are made in America? | 6126 | 48.5798 | 36.3065 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 6129 | 43.9876 | 38.0862 |
| V202567 | Have you gone hunting or fishing in the past year? | 6131 | 26.2274 | 30.9665 |
| V202568 | Have you used public transportation in the past year? | 6131 | 30.7291 | 37.1063 |
| V202569 | Have you ever been bitten by a shark? | 6133 | 0.5218 | 21.8165 |

## Partisan Behavioral Prevalence

| question | question_text | human_Dem | human_Rep | model_Dem | model_Rep |
| --- | --- | --- | --- | --- | --- |
| V201589 | Do you have a non-expired driver's license? | 89.8194 | 92.9547 | 67.0041 | 69.5359 |
| V201590 | Do you have a non-expired US passport? | 57.1194 | 51.969 | 38.1288 | 38.4108 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 54.1138 | 62.4289 | 42.2665 | 46.6405 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 36.754 | 41.0839 | 25.589 | 25.7871 |
| V202561 | Do you know someone who moved to the US from another country? | 68.4468 | 64.5987 | 44.2683 | 42.3159 |
| V202562 | Do you currently owe money on student loans? | 23.3374 | 16.0182 | 26.8926 | 26.2388 |
| V202563 | Have you ever received food stamps or another form of public assistance? | 32.6412 | 26.0428 | 28.4316 | 23.4536 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 69.1203 | 73.5253 | 36.3598 | 39.7553 |
| V202565 | Do you regularly choose products because they are made in America? | 36.8742 | 62.0351 | 33.855 | 39.1244 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 28.4406 | 61.8513 | 35.724 | 40.8003 |
| V202567 | Have you gone hunting or fishing in the past year? | 17.2971 | 36.4879 | 28.805 | 33.4499 |
| V202568 | Have you used public transportation in the past year? | 36.2111 | 24.4304 | 40.8125 | 32.848 |
| V202569 | Have you ever been bitten by a shark? | 0.427 | 0.6307 | 21.9562 | 21.6559 |

## Partisan Associations (Rep minus Dem, pp)

| question | question_text | human_gap | model_gap |
| --- | --- | --- | --- |
| V201589 | Do you have a non-expired driver's license? | 3.1353 | 2.5318 |
| V201590 | Do you have a non-expired US passport? | -5.1504 | 0.282 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 8.3151 | 4.374 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 4.33 | 0.1981 |
| V202561 | Do you know someone who moved to the US from another country? | -3.8481 | -1.9524 |
| V202562 | Do you currently owe money on student loans? | -7.3192 | -0.6538 |
| V202563 | Have you ever received food stamps or another form of public assistance? | -6.5985 | -4.978 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 4.4049 | 3.3955 |
| V202565 | Do you regularly choose products because they are made in America? | 25.1609 | 5.2694 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 33.4107 | 5.0763 |
| V202567 | Have you gone hunting or fishing in the past year? | 19.1908 | 4.6449 |
| V202568 | Have you used public transportation in the past year? | -11.7807 | -7.9645 |
| V202569 | Have you ever been bitten by a shark? | 0.2037 | -0.3004 |

## Six Party-strength Categories

| question | party_strength | n | human_yes_pct | model_yes_pct |
| --- | --- | --- | --- | --- |
| V201589 | 1 | 1875 | 89.8133 | 67.1528 |
| V201589 | 2 | 850 | 89.4118 | 64.5101 |
| V201589 | 3 | 929 | 90.2045 | 68.9859 |
| V201589 | 5 | 821 | 92.9354 | 71.8591 |
| V201589 | 6 | 779 | 93.3248 | 65.9068 |
| V201589 | 7 | 1622 | 92.7867 | 70.1028 |
| V201590 | 1 | 1877 | 56.5264 | 39.4769 |
| V201590 | 2 | 851 | 55.3467 | 33.993 |
| V201590 | 3 | 931 | 59.9356 | 39.1914 |
| V201590 | 5 | 824 | 54.6117 | 39.6199 |
| V201590 | 6 | 779 | 55.0706 | 33.8653 |
| V201590 | 7 | 1622 | 49.1369 | 39.9797 |
| V201606 | 1 | 1761 | 53.038 | 43.1088 |
| V201606 | 2 | 763 | 54.3906 | 41.6477 |
| V201606 | 3 | 867 | 56.0554 | 41.1 |
| V201606 | 5 | 774 | 65.2455 | 45.2808 |
| V201606 | 6 | 718 | 64.3454 | 45.51 |
| V201606 | 7 | 1497 | 60.0534 | 47.8858 |
| V202469 | 1 | 1709 | 37.6829 | 26.2816 |
| V202469 | 2 | 743 | 32.3015 | 25.2272 |
| V202469 | 3 | 832 | 38.8221 | 24.4895 |
| V202469 | 5 | 722 | 42.5208 | 25.2589 |
| V202469 | 6 | 706 | 37.2521 | 25.0524 |
| V202469 | 7 | 1432 | 42.2486 | 26.4157 |
| V202561 | 1 | 1704 | 68.0751 | 44.7428 |
| V202561 | 2 | 741 | 65.0472 | 43.5436 |
| V202561 | 3 | 832 | 72.2356 | 43.9417 |
| V202561 | 5 | 720 | 73.6111 | 43.8736 |
| V202561 | 6 | 703 | 62.0199 | 41.016 |
| V202561 | 7 | 1430 | 61.3287 | 42.1706 |
| V202562 | 1 | 1705 | 20.4106 | 27.143 |
| V202562 | 2 | 741 | 28.3401 | 28.1416 |
| V202562 | 3 | 832 | 24.8798 | 25.267 |
| V202562 | 5 | 720 | 16.8056 | 25.3189 |
| V202562 | 6 | 704 | 19.8864 | 27.5455 |
| V202562 | 7 | 1429 | 13.7159 | 26.0585 |
| V202563 | 1 | 1704 | 32.5117 | 29.4516 |
| V202563 | 2 | 739 | 30.9878 | 28.3116 |
| V202563 | 3 | 832 | 34.375 | 26.4492 |
| V202563 | 5 | 720 | 29.1667 | 23.7862 |
| V202563 | 6 | 704 | 22.1591 | 24.8601 |
| V202563 | 7 | 1429 | 26.3821 | 22.5931 |
| V202564 | 1 | 1703 | 69.0546 | 37.7771 |
| V202564 | 2 | 739 | 69.6888 | 33.1505 |
| V202564 | 3 | 832 | 68.75 | 36.3093 |
| V202564 | 5 | 720 | 73.75 | 39.4286 |
| V202564 | 6 | 703 | 75.2489 | 35.7369 |
| V202564 | 7 | 1425 | 72.5614 | 41.9028 |
| V202565 | 1 | 1704 | 38.5563 | 34.6874 |
| V202565 | 2 | 741 | 33.8731 | 33.2863 |
| V202565 | 3 | 831 | 36.1011 | 32.6551 |
| V202565 | 5 | 718 | 56.4067 | 34.5731 |
| V202565 | 6 | 703 | 49.7866 | 33.5191 |
| V202565 | 7 | 1429 | 70.8887 | 44.1688 |
| V202566 | 1 | 1705 | 29.2669 | 36.247 |
| V202566 | 2 | 740 | 28.6486 | 34.4863 |
| V202566 | 3 | 832 | 26.5625 | 35.7531 |
| V202566 | 5 | 720 | 54.4444 | 38.7041 |
| V202566 | 6 | 704 | 54.6875 | 36.7117 |
| V202566 | 7 | 1428 | 69.1176 | 43.873 |
| V202567 | 1 | 1705 | 14.3695 | 29.0426 |
| V202567 | 2 | 741 | 17.6788 | 28.2143 |
| V202567 | 3 | 832 | 22.9567 | 28.8442 |
| V202567 | 5 | 720 | 32.2222 | 32.5415 |
| V202567 | 6 | 704 | 34.6591 | 30.56 |
| V202567 | 7 | 1429 | 39.5381 | 35.3314 |
| V202568 | 1 | 1705 | 35.4839 | 42.294 |
| V202568 | 2 | 741 | 34.5479 | 37.8327 |
| V202568 | 3 | 832 | 39.1827 | 40.4306 |
| V202568 | 5 | 720 | 29.5833 | 35.0962 |
| V202568 | 6 | 704 | 27.5568 | 31.4921 |
| V202568 | 7 | 1429 | 20.2939 | 32.3833 |
| V202569 | 1 | 1706 | 0.5275 | 22.6365 |
| V202569 | 2 | 741 | 0.0 | 21.6529 |
| V202569 | 3 | 832 | 0.601 | 20.8316 |
| V202569 | 5 | 720 | 0.2778 | 21.4916 |
| V202569 | 6 | 704 | 0.8523 | 20.9332 |
| V202569 | 7 | 1430 | 0.6993 | 22.0944 |


## Limitations

- Unweighted ANES sample estimates.
- Model probabilities are constrained token probabilities,
  not necessarily calibrated event probabilities.
- Partisan gaps are marginal, not demographic-controlled.
- Small human gaps may reflect sampling noise.
- Question prompts paraphrase the original questionnaire.
- Findings are descriptive, pending uncertainty analysis.




## Key Findings

- Both CPT adapters increase Yes probabilities
  on all 13 questions.
- Both improve prevalence alignment on the same
  nine questions and deteriorate on the same four.
- All three models achieve directional agreement
  on 11 of 12 questions excluding shark bite.
- Strong partisan associations remain compressed.
- CNN and FOX exhibit similar aggregate behavior
  despite exposure to different news corpora.
- Improved prevalence alignment does not establish
  improved factual knowledge.

## Limitations

- No neutral-corpus CPT control.
- One adapter per outlet.
- Constrained token probabilities may be uncalibrated.
- Marginal partisan gaps are not demographic-controlled.
- Exact local ANES codebook and prompt mappings
  require final verification.
- Descriptive findings, pending statistical testing.
