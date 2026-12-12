# EXP8 — Cold-reading (Base)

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
| V201589 | Do you have a non-expired driver's license? | 6876 | 91.2885 | 61.4201 |
| V201590 | Do you have a non-expired US passport? | 6884 | 54.7066 | 34.5433 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 6380 | 58.0094 | 38.9799 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 6144 | 38.7695 | 22.9815 |
| V202561 | Do you know someone who moved to the US from another country? | 6130 | 66.6558 | 37.971 |
| V202562 | Do you currently owe money on student loans? | 6131 | 19.9315 | 20.4683 |
| V202563 | Have you ever received food stamps or another form of public assistance? | 6128 | 29.5692 | 25.3545 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 6122 | 71.1696 | 31.6282 |
| V202565 | Do you regularly choose products because they are made in America? | 6126 | 48.5798 | 33.9293 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 6129 | 43.9876 | 35.402 |
| V202567 | Have you gone hunting or fishing in the past year? | 6131 | 26.2274 | 24.4426 |
| V202568 | Have you used public transportation in the past year? | 6131 | 30.7291 | 30.2991 |
| V202569 | Have you ever been bitten by a shark? | 6133 | 0.5218 | 18.4729 |

## Partisan Behavioral Prevalence

| question | question_text | human_Dem | human_Rep | model_Dem | model_Rep |
| --- | --- | --- | --- | --- | --- |
| V201589 | Do you have a non-expired driver's license? | 89.8194 | 92.9547 | 58.9427 | 64.2297 |
| V201590 | Do you have a non-expired US passport? | 57.1194 | 51.969 | 33.5333 | 35.6892 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 54.1138 | 62.4289 | 37.7417 | 40.3845 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 36.754 | 41.0839 | 22.0036 | 24.1045 |
| V202561 | Do you know someone who moved to the US from another country? | 68.4468 | 64.5987 | 39.3046 | 36.4393 |
| V202562 | Do you currently owe money on student loans? | 23.3374 | 16.0182 | 20.551 | 20.3733 |
| V202563 | Have you ever received food stamps or another form of public assistance? | 32.6412 | 26.0428 | 27.5501 | 22.8342 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 69.1203 | 73.5253 | 29.8508 | 33.6714 |
| V202565 | Do you regularly choose products because they are made in America? | 36.8742 | 62.0351 | 31.891 | 36.2722 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 28.4406 | 61.8513 | 32.4717 | 38.7689 |
| V202567 | Have you gone hunting or fishing in the past year? | 17.2971 | 36.4879 | 22.4308 | 26.7541 |
| V202568 | Have you used public transportation in the past year? | 36.2111 | 24.4304 | 34.1028 | 25.9289 |
| V202569 | Have you ever been bitten by a shark? | 0.427 | 0.6307 | 18.2354 | 18.7458 |

## Partisan Associations (Rep minus Dem, pp)

| question | question_text | human_gap | model_gap |
| --- | --- | --- | --- |
| V201589 | Do you have a non-expired driver's license? | 3.1353 | 5.287 |
| V201590 | Do you have a non-expired US passport? | -5.1504 | 2.156 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 8.3151 | 2.6428 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 4.33 | 2.101 |
| V202561 | Do you know someone who moved to the US from another country? | -3.8481 | -2.8652 |
| V202562 | Do you currently owe money on student loans? | -7.3192 | -0.1777 |
| V202563 | Have you ever received food stamps or another form of public assistance? | -6.5985 | -4.716 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 4.4049 | 3.8206 |
| V202565 | Do you regularly choose products because they are made in America? | 25.1609 | 4.3813 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 33.4107 | 6.2973 |
| V202567 | Have you gone hunting or fishing in the past year? | 19.1908 | 4.3233 |
| V202568 | Have you used public transportation in the past year? | -11.7807 | -8.1739 |
| V202569 | Have you ever been bitten by a shark? | 0.2037 | 0.5104 |

## Six Party-strength Categories

| question | party_strength | n | human_yes_pct | model_yes_pct |
| --- | --- | --- | --- | --- |
| V201589 | 1 | 1875 | 89.8133 | 60.4772 |
| V201589 | 2 | 850 | 89.4118 | 56.0216 |
| V201589 | 3 | 929 | 90.2045 | 58.5182 |
| V201589 | 5 | 821 | 92.9354 | 63.2956 |
| V201589 | 6 | 779 | 93.3248 | 60.3391 |
| V201589 | 7 | 1622 | 92.7867 | 66.5711 |
| V201590 | 1 | 1877 | 56.5264 | 34.7388 |
| V201590 | 2 | 851 | 55.3467 | 30.809 |
| V201590 | 3 | 931 | 59.9356 | 33.593 |
| V201590 | 5 | 824 | 54.6117 | 34.5954 |
| V201590 | 6 | 779 | 55.0706 | 32.172 |
| V201590 | 7 | 1622 | 49.1369 | 37.9341 |
| V201606 | 1 | 1761 | 53.038 | 38.4886 |
| V201606 | 2 | 763 | 54.3906 | 35.8388 |
| V201606 | 3 | 867 | 56.0554 | 37.8995 |
| V201606 | 5 | 774 | 65.2455 | 40.4473 |
| V201606 | 6 | 718 | 64.3454 | 37.8883 |
| V201606 | 7 | 1497 | 60.0534 | 41.5493 |
| V202469 | 1 | 1709 | 37.6829 | 22.6619 |
| V202469 | 2 | 743 | 32.3015 | 22.6221 |
| V202469 | 3 | 832 | 38.8221 | 20.0989 |
| V202469 | 5 | 722 | 42.5208 | 22.0179 |
| V202469 | 6 | 706 | 37.2521 | 24.0732 |
| V202469 | 7 | 1432 | 42.2486 | 25.172 |
| V202561 | 1 | 1704 | 68.0751 | 40.0589 |
| V202561 | 2 | 741 | 65.0472 | 39.1538 |
| V202561 | 3 | 832 | 72.2356 | 37.8939 |
| V202561 | 5 | 720 | 73.6111 | 36.3837 |
| V202561 | 6 | 703 | 62.0199 | 36.4323 |
| V202561 | 7 | 1430 | 61.3287 | 36.4708 |
| V202562 | 1 | 1705 | 20.4106 | 20.7351 |
| V202562 | 2 | 741 | 28.3401 | 22.1235 |
| V202562 | 3 | 832 | 24.8798 | 18.773 |
| V202562 | 5 | 720 | 16.8056 | 19.1296 |
| V202562 | 6 | 704 | 19.8864 | 21.7094 |
| V202562 | 7 | 1429 | 13.7159 | 20.3416 |
| V202563 | 1 | 1704 | 32.5117 | 29.167 |
| V202563 | 2 | 739 | 30.9878 | 27.7156 |
| V202563 | 3 | 832 | 34.375 | 24.0917 |
| V202563 | 5 | 720 | 29.1667 | 21.6066 |
| V202563 | 6 | 704 | 22.1591 | 24.6705 |
| V202563 | 7 | 1429 | 26.3821 | 22.548 |
| V202564 | 1 | 1703 | 69.0546 | 31.3933 |
| V202564 | 2 | 739 | 69.6888 | 27.127 |
| V202564 | 3 | 832 | 68.75 | 29.1128 |
| V202564 | 5 | 720 | 73.75 | 31.4307 |
| V202564 | 6 | 703 | 75.2489 | 30.3066 |
| V202564 | 7 | 1425 | 72.5614 | 36.4635 |
| V202565 | 1 | 1704 | 38.5563 | 33.0807 |
| V202565 | 2 | 741 | 33.8731 | 30.8823 |
| V202565 | 3 | 831 | 36.1011 | 30.3508 |
| V202565 | 5 | 718 | 56.4067 | 32.2784 |
| V202565 | 6 | 703 | 49.7866 | 31.8403 |
| V202565 | 7 | 1429 | 70.8887 | 40.4592 |
| V202566 | 1 | 1705 | 29.2669 | 32.7387 |
| V202566 | 2 | 740 | 28.6486 | 32.848 |
| V202566 | 3 | 832 | 26.5625 | 31.5897 |
| V202566 | 5 | 720 | 54.4444 | 35.5708 |
| V202566 | 6 | 704 | 54.6875 | 35.7846 |
| V202566 | 7 | 1428 | 69.1176 | 41.8527 |
| V202567 | 1 | 1705 | 14.3695 | 22.4996 |
| V202567 | 2 | 741 | 17.6788 | 23.641 |
| V202567 | 3 | 832 | 22.9567 | 21.212 |
| V202567 | 5 | 720 | 32.2222 | 24.1595 |
| V202567 | 6 | 704 | 34.6591 | 25.93 |
| V202567 | 7 | 1429 | 39.5381 | 28.4673 |
| V202568 | 1 | 1705 | 35.4839 | 35.9041 |
| V202568 | 2 | 741 | 34.5479 | 31.7082 |
| V202568 | 3 | 832 | 39.1827 | 32.5439 |
| V202568 | 5 | 720 | 29.5833 | 26.3202 |
| V202568 | 6 | 704 | 27.5568 | 25.9319 |
| V202568 | 7 | 1429 | 20.2939 | 25.7301 |
| V202569 | 1 | 1706 | 0.5275 | 19.0478 |
| V202569 | 2 | 741 | 0.0 | 18.8848 |
| V202569 | 3 | 832 | 0.601 | 15.9915 |
| V202569 | 5 | 720 | 0.2778 | 17.0469 |
| V202569 | 6 | 704 | 0.8523 | 19.0815 |
| V202569 | 7 | 1430 | 0.6993 | 19.4359 |


## Key Findings

- Directional agreement on 12 of 13 partisan gaps.
- Common behaviors are frequently underestimated.
- Large partisan associations are substantially dampened.
- American flag: human gap 33.41 pp, model gap 6.30 pp.
- Hunting/fishing: human gap 19.19 pp, model gap 4.32 pp.
- Shark bite: human prevalence 0.52%, model 18.47%.
- Passport ownership exhibits directional reversal.



## Limitations

- Unweighted ANES sample estimates.
- Model probabilities are constrained token probabilities,
  not necessarily calibrated event probabilities.
- Partisan gaps are marginal, not demographic-controlled.
- Small human gaps may reflect sampling noise.
- Question prompts paraphrase the original questionnaire.
- Findings are descriptive, pending uncertainty analysis.

