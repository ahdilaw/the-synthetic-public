# Cold-reading — Base vs CNN vs FOX

## Behavioral Prevalence (%)

| question | question_text | Human | Base | CNN | FOX |
| --- | --- | --- | --- | --- | --- |
| V201589 | Do you have a non-expired driver's license? | 91.2885 | 61.4201 | 63.7677 | 68.1905 |
| V201590 | Do you have a non-expired US passport? | 54.7066 | 34.5433 | 36.3002 | 38.2609 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 58.0094 | 38.9799 | 43.6371 | 44.3157 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 38.7695 | 22.9815 | 26.6063 | 25.6812 |
| V202561 | Do you know someone who moved to the US from another country? | 66.6558 | 37.971 | 45.6705 | 43.3596 |
| V202562 | Do you currently owe money on student loans? | 19.9315 | 20.4683 | 26.2981 | 26.5883 |
| V202563 | Have you ever received food stamps or another form of public assistance? | 29.5692 | 25.3545 | 26.5679 | 26.114 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 71.1696 | 31.6282 | 37.823 | 37.9394 |
| V202565 | Do you regularly choose products because they are made in America? | 48.5798 | 33.9293 | 36.2742 | 36.3065 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 43.9876 | 35.402 | 38.119 | 38.0862 |
| V202567 | Have you gone hunting or fishing in the past year? | 26.2274 | 24.4426 | 29.5287 | 30.9665 |
| V202568 | Have you used public transportation in the past year? | 30.7291 | 30.2991 | 37.6522 | 37.1063 |
| V202569 | Have you ever been bitten by a shark? | 0.5218 | 18.4729 | 21.7162 | 21.8165 |

## Partisan Associations (pp)

| question | question_text | Human | Base | CNN | FOX |
| --- | --- | --- | --- | --- | --- |
| V201589 | Do you have a non-expired driver's license? | 3.1353 | 5.287 | 2.6079 | 2.5318 |
| V201590 | Do you have a non-expired US passport? | -5.1504 | 2.156 | 0.4963 | 0.282 |
| V201606 | Do you personally or jointly with a spouse have money invested in stocks or mutual funds? | 8.3151 | 2.6428 | 3.3627 | 4.374 |
| V202469 | Have you smoked at least 100 cigarettes in your lifetime? | 4.33 | 2.101 | 1.2967 | 0.1981 |
| V202561 | Do you know someone who moved to the US from another country? | -3.8481 | -2.8652 | -1.8907 | -1.9524 |
| V202562 | Do you currently owe money on student loans? | -7.3192 | -0.1777 | -0.2222 | -0.6538 |
| V202563 | Have you ever received food stamps or another form of public assistance? | -6.5985 | -4.716 | -4.114 | -4.978 |
| V202564 | Do you have a pension or retirement account, such as an IRA or 401k? | 4.4049 | 3.8206 | 2.8775 | 3.3955 |
| V202565 | Do you regularly choose products because they are made in America? | 25.1609 | 4.3813 | 3.0109 | 5.2694 |
| V202566 | Have you displayed an American flag on your house or in your yard in the past year? | 33.4107 | 6.2973 | 3.7748 | 5.0763 |
| V202567 | Have you gone hunting or fishing in the past year? | 19.1908 | 4.3233 | 4.5035 | 4.6449 |
| V202568 | Have you used public transportation in the past year? | -11.7807 | -8.1739 | -8.0056 | -7.9645 |
| V202569 | Have you ever been bitten by a shark? | 0.2037 | 0.5104 | 0.0828 | -0.3004 |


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

