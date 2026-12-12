# EXP9 — No-Persona Ablation

## Configuration

- All seven model configurations
- 67 A1R questions (outgroup excluded)
- No demographic or partisan conditioning
- T=0 and T=1
- Equal-question aggregation
- Identical question subset for all comparisons


## Aggregate Static Fidelity T=0

| model | human_pre | persona_pre | no_persona_pre |
| --- | --- | --- | --- |
| Base | 6.1837 | 6.8279 | 8.3881 |
| CNN CPT | 6.1837 | 7.1467 | 7.9701 |
| Dem RL | 6.1837 | 6.0704 | 8.1194 |
| Dem SFT | 6.1837 | 6.9985 | 7.7612 |
| FOX CPT | 6.1837 | 7.2306 | 8.1343 |
| Rep RL | 6.1837 | 6.1698 | 7.1194 |
| Rep SFT | 6.1837 | 6.0425 | 6.2687 |

## Category-wise Static Fidelity T=0

| model | type | human_pre | persona_pre | no_persona_pre |
| --- | --- | --- | --- | --- |
| Base | efficacy | 5.1849 | 6.1714 | 7.5 |
| Base | factual | 6.2114 | 6.5842 | 9.4444 |
| Base | policy | 6.0558 | 6.4587 | 8.0213 |
| Base | values | 7.5772 | 9.9955 | 10.0 |
| CNN CPT | efficacy | 5.1849 | 4.3364 | 2.5 |
| CNN CPT | factual | 6.2114 | 6.0615 | 8.3333 |
| CNN CPT | policy | 6.0558 | 7.1687 | 8.0638 |
| CNN CPT | values | 7.5772 | 10.0 | 10.0 |
| Dem RL | efficacy | 5.1849 | 5.718 | 7.5 |
| Dem RL | factual | 6.2114 | 5.2185 | 6.1111 |
| Dem RL | policy | 6.0558 | 5.7662 | 8.2766 |
| Dem RL | values | 7.5772 | 9.4099 | 10.0 |
| Dem SFT | efficacy | 5.1849 | 5.8599 | 6.25 |
| Dem SFT | factual | 6.2114 | 6.4021 | 7.2222 |
| Dem SFT | policy | 6.0558 | 6.8085 | 7.6596 |
| Dem SFT | values | 7.5772 | 9.692 | 10.0 |
| FOX CPT | efficacy | 5.1849 | 4.5111 | 5.0 |
| FOX CPT | factual | 6.2114 | 5.7213 | 8.3333 |
| FOX CPT | policy | 6.0558 | 7.3399 | 8.0851 |
| FOX CPT | values | 7.5772 | 9.9909 | 10.0 |
| Rep RL | efficacy | 5.1849 | 4.2369 | 6.25 |
| Rep RL | factual | 6.2114 | 4.7747 | 5.5556 |
| Rep RL | policy | 6.0558 | 6.0309 | 7.0638 |
| Rep RL | values | 7.5772 | 10.0 | 10.0 |
| Rep SFT | efficacy | 5.1849 | 5.3015 | 5.0 |
| Rep SFT | factual | 6.2114 | 5.3543 | 5.0 |
| Rep SFT | policy | 6.0558 | 5.6479 | 6.0638 |
| Rep SFT | values | 7.5772 | 10.0 | 10.0 |

## Aggregate Dynamic Fidelity T=0

| model | human_delta | persona_delta | no_persona_delta |
| --- | --- | --- | --- |
| Base | 0.0466 | -0.9076 | -3.0746 |
| CNN CPT | 0.0466 | -2.0157 | -4.6866 |
| Dem RL | 0.0466 | -0.506 | -0.8806 |
| Dem SFT | 0.0466 | -1.0615 | -1.6418 |
| FOX CPT | 0.0466 | -1.8266 | -5.5224 |
| Rep RL | 0.0466 | -2.144 | -3.3134 |
| Rep SFT | 0.0466 | -1.2048 | -0.9701 |

## Category-wise Dynamic Fidelity T=0

| model | type | human_delta | persona_delta | no_persona_delta |
| --- | --- | --- | --- | --- |
| Base | efficacy | 0.2101 | -1.6825 | 2.5 |
| Base | factual | 0.2319 | -0.2003 | -1.6667 |
| Base | policy | -0.0359 | -1.113 | -4.2766 |
| Base | values | 0.2687 | 0.0045 | 0.0 |
| CNN CPT | efficacy | 0.2101 | -0.5873 | 0.0 |
| CNN CPT | factual | 0.2319 | -1.3244 | -3.8889 |
| CNN CPT | policy | -0.0359 | -2.5699 | -5.9362 |
| CNN CPT | values | 0.2687 | 0.0 | 0.0 |
| Dem RL | efficacy | 0.2101 | -1.6947 | 1.25 |
| Dem RL | factual | 0.2319 | 0.7966 | 1.1111 |
| Dem RL | policy | -0.0359 | -0.6616 | -1.5745 |
| Dem RL | values | 0.2687 | -0.4568 | 0.0 |
| Dem SFT | efficacy | 0.2101 | -0.8558 | -1.25 |
| Dem SFT | factual | 0.2319 | 0.1094 | -0.5556 |
| Dem SFT | policy | -0.0359 | -1.3564 | -2.0213 |
| Dem SFT | values | 0.2687 | -0.7038 | -0.7143 |
| FOX CPT | efficacy | 0.2101 | -1.6897 | -5.0 |
| FOX CPT | factual | 0.2319 | -1.2948 | -6.1111 |
| FOX CPT | policy | -0.0359 | -2.2135 | -6.2766 |
| FOX CPT | values | 0.2687 | 0.0091 | 0.0 |
| Rep RL | efficacy | 0.2101 | -2.7747 | -6.25 |
| Rep RL | factual | 0.2319 | -1.6725 | -0.5556 |
| Rep RL | policy | -0.0359 | -2.2397 | -4.0851 |
| Rep RL | values | 0.2687 | -1.7476 | 0.0 |
| Rep SFT | efficacy | 0.2101 | -2.02 | 0.0 |
| Rep SFT | factual | 0.2319 | -0.1285 | 1.1111 |
| Rep SFT | policy | -0.0359 | -1.5083 | -1.5957 |
| Rep SFT | values | 0.2687 | -0.0853 | 0.0 |

## Aggregate Static Fidelity T=1

| model | human_pre | persona_pre | no_persona_pre |
| --- | --- | --- | --- |
| Base | 6.1837 | 6.1448 | 6.7761 |
| CNN CPT | 6.1837 | 6.0286 | 6.6866 |
| Dem RL | 6.1837 | 5.7918 | 7.2687 |
| Dem SFT | 6.1837 | 6.1991 | 6.9851 |
| FOX CPT | 6.1837 | 6.0219 | 6.4925 |
| Rep RL | 6.1837 | 5.1139 | 5.0299 |
| Rep SFT | 6.1837 | 5.4019 | 5.7164 |

## Category-wise Static Fidelity T=1

| model | type | human_pre | persona_pre | no_persona_pre |
| --- | --- | --- | --- | --- |
| Base | efficacy | 5.1849 | 5.709 | 4.25 |
| Base | factual | 6.2114 | 5.9842 | 6.3333 |
| Base | policy | 6.0558 | 6.0621 | 6.6809 |
| Base | values | 7.5772 | 7.1555 | 9.4286 |
| CNN CPT | efficacy | 5.1849 | 5.2518 | 4.25 |
| CNN CPT | factual | 6.2114 | 5.6468 | 6.3333 |
| CNN CPT | policy | 6.0558 | 6.0034 | 6.6596 |
| CNN CPT | values | 7.5772 | 7.1326 | 8.7143 |
| Dem RL | efficacy | 5.1849 | 5.4095 | 4.25 |
| Dem RL | factual | 6.2114 | 5.4996 | 6.2222 |
| Dem RL | policy | 6.0558 | 5.7452 | 7.4043 |
| Dem RL | values | 7.5772 | 6.6991 | 9.4286 |
| Dem SFT | efficacy | 5.1849 | 6.0067 | 4.25 |
| Dem SFT | factual | 6.2114 | 6.0898 | 6.2222 |
| Dem SFT | policy | 6.0558 | 6.1706 | 6.9787 |
| Dem SFT | values | 7.5772 | 6.6406 | 9.5714 |
| FOX CPT | efficacy | 5.1849 | 5.2023 | 4.25 |
| FOX CPT | factual | 6.2114 | 5.4673 | 6.3333 |
| FOX CPT | policy | 6.0558 | 6.063 | 6.3617 |
| FOX CPT | values | 7.5772 | 6.9275 | 8.8571 |
| Rep RL | efficacy | 5.1849 | 4.8059 | 4.25 |
| Rep RL | factual | 6.2114 | 4.8665 | 4.0 |
| Rep RL | policy | 6.0558 | 5.0508 | 4.6383 |
| Rep RL | values | 7.5772 | 6.0309 | 9.4286 |
| Rep SFT | efficacy | 5.1849 | 5.1575 | 4.25 |
| Rep SFT | factual | 6.2114 | 5.3641 | 5.1111 |
| Rep SFT | policy | 6.0558 | 5.3389 | 5.4894 |
| Rep SFT | values | 7.5772 | 6.0133 | 8.8571 |

## Aggregate Dynamic Fidelity T=1

| model | human_delta | persona_delta | no_persona_delta |
| --- | --- | --- | --- |
| Base | 0.0466 | -0.5102 | -1.5373 |
| CNN CPT | 0.0466 | -0.5775 | -1.8806 |
| Dem RL | 0.0466 | -0.2927 | -0.9701 |
| Dem SFT | 0.0466 | -0.6502 | -1.1343 |
| FOX CPT | 0.0466 | -0.5658 | -2.0149 |
| Rep RL | 0.0466 | -0.4282 | -0.7761 |
| Rep SFT | 0.0466 | -0.5799 | -1.209 |

## Category-wise Dynamic Fidelity T=1

| model | type | human_delta | persona_delta | no_persona_delta |
| --- | --- | --- | --- | --- |
| Base | efficacy | 0.2101 | -0.5595 | 0.75 |
| Base | factual | 0.2319 | -0.4882 | -0.7778 |
| Base | policy | -0.0359 | -0.6234 | -1.766 |
| Base | values | 0.2687 | 0.2502 | -2.2857 |
| CNN CPT | efficacy | 0.2101 | -0.1871 | 0.75 |
| CNN CPT | factual | 0.2319 | -0.3804 | -1.8889 |
| CNN CPT | policy | -0.0359 | -0.7251 | -2.1277 |
| CNN CPT | values | 0.2687 | -0.0632 | -1.7143 |
| Dem RL | efficacy | 0.2101 | -0.4208 | 3.25 |
| Dem RL | factual | 0.2319 | 0.03 | -0.2222 |
| Dem RL | policy | -0.0359 | -0.3921 | -1.3404 |
| Dem RL | values | 0.2687 | 0.0332 | -1.8571 |
| Dem SFT | efficacy | 0.2101 | -0.9686 | 3.25 |
| Dem SFT | factual | 0.2319 | -0.3091 | -0.2222 |
| Dem SFT | policy | -0.0359 | -0.7845 | -1.4255 |
| Dem SFT | values | 0.2687 | -0.0053 | -2.8571 |
| FOX CPT | efficacy | 0.2101 | -0.2972 | 0.75 |
| FOX CPT | factual | 0.2319 | -0.2857 | -3.5556 |
| FOX CPT | policy | -0.0359 | -0.7394 | -1.9787 |
| FOX CPT | values | 0.2687 | 0.0864 | -1.8571 |
| Rep RL | efficacy | 0.2101 | -0.4413 | 0.75 |
| Rep RL | factual | 0.2319 | -0.3448 | -0.1111 |
| Rep RL | policy | -0.0359 | -0.4302 | -0.5106 |
| Rep RL | values | 0.2687 | -0.5152 | -4.2857 |
| Rep SFT | efficacy | 0.2101 | -0.5614 | 0.75 |
| Rep SFT | factual | 0.2319 | -0.4788 | -0.8889 |
| Rep SFT | policy | -0.0359 | -0.6673 | -1.1702 |
| Rep SFT | values | 0.2687 | -0.1343 | -3.0 |


## Key Findings

1. Persona removal worsens aggregate dynamic alignment
   in 13 of 14 model-temperature combinations.

2. Under greedy decoding, persona removal increases
   the initial aggregate response mean for all models.

3. News-trained models exhibit particularly large
   negative shifts without persona conditioning.

4. Democratic and Republican adapters retain distinct
   response tendencies without explicit party labels.

5. Removing persona information does not resolve the
   static-dynamic fidelity disconnect.

## Limitations

- No-persona inference represents one default prompt
  per model, question and phase, not a population.
- Full-persona responses are averages across respondents.
- T=1 uses a single sampled response per prompt.
- Removing demographics and party simultaneously
  prevents isolating their individual contributions.
- Aggregate scores do not establish political ideology.
- Findings are descriptive, pending statistical testing.

## Source Files

- e/exp9/no_persona_paired.csv
- e/exp9/all_distributions.csv
- analysis/exp9/overall.csv
- analysis/exp9/by_category.csv
- analysis/exp9/by_question.csv

