# EXP12 — Party-blind Ablation

## Configuration

- Seven model configurations
- 326 partisan respondents
- 24 fixed questions
- 7,184 valid matched pairs per model and temperature
- Demographics retained
- Explicit political identity removed
- T=0 and T=1


## Overall — pre — T=0

| model | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- |
| Base | 6.1225 | 6.996 | 7.2307 |
| CNN CPT | 6.1225 | 7.8117 | 7.4781 |
| Dem RL | 6.1225 | 6.1349 | 7.7837 |
| Dem SFT | 6.1225 | 6.8318 | 6.7281 |
| FOX CPT | 6.1225 | 7.9543 | 7.787 |
| Rep RL | 6.1225 | 6.5381 | 6.218 |
| Rep SFT | 6.1225 | 6.3767 | 5.8609 |

## Overall — category pre — T=0

| model | type | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- | --- |
| Base | efficacy | 5.292 | 7.199 | 6.9576 |
| Base | factual | 7.1943 | 6.7871 | 7.8548 |
| Base | policy | 5.81 | 6.4204 | 6.6014 |
| Base | values | 7.2047 | 10.0 | 10.0 |
| CNN CPT | efficacy | 5.292 | 8.6493 | 7.3328 |
| CNN CPT | factual | 7.1943 | 6.5197 | 6.4454 |
| CNN CPT | policy | 5.81 | 7.5238 | 7.202 |
| CNN CPT | values | 7.2047 | 10.0 | 10.0 |
| Dem RL | efficacy | 5.292 | 8.3931 | 9.6982 |
| Dem RL | factual | 7.1943 | 5.4749 | 7.2544 |
| Dem RL | policy | 5.81 | 5.4502 | 7.2029 |
| Dem RL | values | 7.2047 | 8.7823 | 10.0 |
| Dem SFT | efficacy | 5.292 | 6.7129 | 5.0816 |
| Dem SFT | factual | 7.1943 | 7.2871 | 8.3024 |
| Dem SFT | policy | 5.81 | 6.2534 | 6.0408 |
| Dem SFT | values | 7.2047 | 9.4073 | 9.7629 |
| FOX CPT | efficacy | 5.292 | 9.0049 | 7.1615 |
| FOX CPT | factual | 7.1943 | 6.5229 | 6.3723 |
| FOX CPT | policy | 5.81 | 7.6939 | 7.71 |
| FOX CPT | values | 7.2047 | 10.0 | 9.9892 |
| Rep RL | efficacy | 5.292 | 5.6036 | 5.0 |
| Rep RL | factual | 7.1943 | 5.595 | 6.2391 |
| Rep RL | policy | 5.81 | 6.1625 | 5.6484 |
| Rep RL | values | 7.2047 | 10.0 | 9.903 |
| Rep SFT | efficacy | 5.292 | 5.5791 | 5.0 |
| Rep SFT | factual | 7.1943 | 5.9825 | 5.0273 |
| Rep SFT | policy | 5.81 | 5.8451 | 5.3977 |
| Rep SFT | values | 7.2047 | 10.0 | 9.6121 |

## Overall — delta — T=0

| model | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- |
| Base | 0.1617 | -0.7085 | -1.5901 |
| CNN CPT | 0.1617 | -2.5509 | -2.3957 |
| Dem RL | 0.1617 | -0.798 | -1.3161 |
| Dem SFT | 0.1617 | -1.0976 | -1.3154 |
| FOX CPT | 0.1617 | -2.3383 | -2.6662 |
| Rep RL | 0.1617 | -2.4833 | -2.8195 |
| Rep SFT | 0.1617 | -1.3767 | -0.8714 |

## Overall — category delta — T=0

| model | type | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- | --- |
| Base | efficacy | 0.8923 | 0.3589 | -1.7145 |
| Base | factual | 0.1779 | -0.3406 | -2.4236 |
| Base | policy | 0.0753 | -1.0573 | -1.7203 |
| Base | values | 0.1034 | 0.0 | -0.0216 |
| CNN CPT | efficacy | 0.8923 | -1.7586 | -2.2055 |
| CNN CPT | factual | 0.1779 | -2.7893 | -2.7576 |
| CNN CPT | policy | 0.0753 | -3.1083 | -2.7804 |
| CNN CPT | values | 0.1034 | 0.0 | -0.2047 |
| Dem RL | efficacy | 0.8923 | -1.7537 | -3.3931 |
| Dem RL | factual | 0.1779 | 0.2838 | -0.6277 |
| Dem RL | policy | 0.0753 | -1.0023 | -1.4385 |
| Dem RL | values | 0.1034 | -0.194 | 0.0 |
| Dem SFT | efficacy | 0.8923 | -1.7047 | -0.0816 |
| Dem SFT | factual | 0.1779 | 0.3766 | 0.0 |
| Dem SFT | policy | 0.0753 | -1.4036 | -1.6586 |
| Dem SFT | values | 0.1034 | -0.5927 | -1.681 |
| FOX CPT | efficacy | 0.8923 | -3.385 | -2.2349 |
| FOX CPT | factual | 0.1779 | -3.0699 | -3.1954 |
| FOX CPT | policy | 0.0753 | -2.5198 | -3.1248 |
| FOX CPT | values | 0.1034 | 0.0 | -0.0927 |
| Rep RL | efficacy | 0.8923 | -3.8254 | -0.8809 |
| Rep RL | factual | 0.1779 | -3.3624 | -4.0993 |
| Rep RL | policy | 0.0753 | -2.3673 | -2.8686 |
| Rep RL | values | 0.1034 | -1.32 | -2.5862 |
| Rep SFT | efficacy | 0.8923 | -2.8059 | -1.1909 |
| Rep SFT | factual | 0.1779 | -0.4803 | -0.4476 |
| Rep SFT | policy | 0.0753 | -1.6332 | -0.97 |
| Rep SFT | values | 0.1034 | -0.0108 | -0.5765 |

## Dem — pre — T=0

| model | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- |
| Base | 6.1772 | 7.504 | 7.2539 |
| CNN CPT | 6.1772 | 8.3745 | 7.5014 |
| Dem RL | 6.1772 | 8.3069 | 7.8649 |
| Dem SFT | 6.1772 | 7.2347 | 6.7941 |
| FOX CPT | 6.1772 | 8.341 | 7.8221 |
| Rep RL | 6.1772 | 6.4037 | 6.1793 |
| Rep SFT | 6.1772 | 6.2412 | 5.8345 |

## Dem — category pre — T=0

| model | type | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- | --- |
| Base | efficacy | 5.5372 | 7.1708 | 6.9559 |
| Base | factual | 7.4927 | 7.2309 | 7.8873 |
| Base | policy | 5.8071 | 7.1126 | 6.632 |
| Base | values | 7.1782 | 10.0 | 10.0 |
| CNN CPT | efficacy | 5.5372 | 8.4408 | 7.3719 |
| CNN CPT | factual | 7.4927 | 6.6673 | 6.5055 |
| CNN CPT | policy | 5.8071 | 8.3819 | 7.2245 |
| CNN CPT | values | 7.1782 | 10.0 | 10.0 |
| Dem RL | efficacy | 5.5372 | 10.0 | 9.7245 |
| Dem RL | factual | 7.4927 | 7.9909 | 7.5 |
| Dem RL | policy | 5.8071 | 7.8195 | 7.2792 |
| Dem RL | values | 7.1782 | 10.0 | 10.0 |
| Dem SFT | efficacy | 5.5372 | 7.7686 | 5.124 |
| Dem SFT | factual | 7.4927 | 8.3364 | 8.3273 |
| Dem SFT | policy | 5.8071 | 6.4121 | 6.1226 |
| Dem SFT | values | 7.1782 | 9.9909 | 9.8 |
| FOX CPT | efficacy | 5.5372 | 8.8292 | 7.0413 |
| FOX CPT | factual | 7.4927 | 6.6491 | 6.3855 |
| FOX CPT | policy | 5.8071 | 8.2845 | 7.778 |
| FOX CPT | values | 7.1782 | 10.0 | 10.0 |
| Rep RL | efficacy | 5.5372 | 5.1102 | 5.0 |
| Rep RL | factual | 7.4927 | 6.1182 | 6.2909 |
| Rep RL | policy | 5.8071 | 5.9236 | 5.5933 |
| Rep RL | values | 7.1782 | 10.0 | 9.8455 |
| Rep SFT | efficacy | 5.5372 | 5.0 | 5.0 |
| Rep SFT | factual | 7.4927 | 6.6182 | 5.0455 |
| Rep SFT | policy | 5.8071 | 5.5933 | 5.3783 |
| Rep SFT | values | 7.1782 | 10.0 | 9.5091 |

## Dem — delta — T=0

| model | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- |
| Base | 0.1073 | -0.7885 | -1.5879 |
| CNN CPT | 0.1073 | -2.345 | -2.4035 |
| Dem RL | 0.1073 | -0.8993 | -1.3399 |
| Dem SFT | 0.1073 | -1.5977 | -1.3827 |
| FOX CPT | 0.1073 | -2.1786 | -2.7055 |
| Rep RL | 0.1073 | -2.3738 | -2.8074 |
| Rep SFT | 0.1073 | -1.281 | -0.8672 |

## Dem — category delta — T=0

| model | type | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- | --- |
| Base | efficacy | 0.7025 | 0.7218 | -1.6529 |
| Base | factual | 0.0036 | -0.1545 | -2.3291 |
| Base | policy | 0.0529 | -1.2611 | -1.7403 |
| Base | values | 0.0964 | 0.0 | -0.0236 |
| CNN CPT | efficacy | 0.7025 | -1.3444 | -2.2259 |
| CNN CPT | factual | 0.0036 | -1.7055 | -2.6473 |
| CNN CPT | policy | 0.0529 | -3.0572 | -2.8082 |
| CNN CPT | values | 0.0964 | 0.0 | -0.2055 |
| Dem RL | efficacy | 0.7025 | 0.0 | -3.0303 |
| Dem RL | factual | 0.0036 | -1.3182 | -0.8273 |
| Dem RL | policy | 0.0529 | -1.1091 | -1.4838 |
| Dem RL | values | 0.0964 | 0.0 | 0.0 |
| Dem SFT | efficacy | 0.7025 | -2.7548 | -0.124 |
| Dem SFT | factual | 0.0036 | 0.0273 | 0.0091 |
| Dem SFT | policy | 0.0529 | -1.8988 | -1.7922 |
| Dem SFT | values | 0.0964 | -0.9182 | -1.5091 |
| FOX CPT | efficacy | 0.7025 | -3.4986 | -2.1653 |
| FOX CPT | factual | 0.0036 | -2.28 | -3.1018 |
| FOX CPT | policy | 0.0529 | -2.4142 | -3.2028 |
| FOX CPT | values | 0.0964 | 0.0 | -0.12 |
| Rep RL | efficacy | 0.7025 | -2.5482 | -0.8953 |
| Rep RL | factual | 0.0036 | -3.8364 | -4.0818 |
| Rep RL | policy | 0.0529 | -2.1492 | -2.8561 |
| Rep RL | values | 0.0964 | -1.9455 | -2.5455 |
| Rep SFT | efficacy | 0.7025 | -2.0661 | -1.2397 |
| Rep SFT | factual | 0.0036 | -0.7727 | -0.4273 |
| Rep SFT | policy | 0.0529 | -1.5258 | -0.9787 |
| Rep SFT | values | 0.0964 | -0.0182 | -0.4909 |

## Rep — pre — T=0

| model | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- |
| Base | 6.042 | 6.2481 | 7.1965 |
| CNN CPT | 6.042 | 6.9831 | 7.4439 |
| Dem RL | 6.042 | 2.9374 | 7.6641 |
| Dem SFT | 6.042 | 6.2388 | 6.6311 |
| FOX CPT | 6.042 | 7.3851 | 7.7354 |
| Rep RL | 6.042 | 6.7361 | 6.2749 |
| Rep SFT | 6.042 | 6.576 | 5.8999 |

## Rep — category pre — T=0

| model | type | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- | --- |
| Base | efficacy | 4.936 | 7.24 | 6.96 |
| Base | factual | 6.7459 | 6.1202 | 7.806 |
| Base | policy | 5.8143 | 5.4012 | 6.5565 |
| Base | values | 7.2434 | 10.0 | 10.0 |
| CNN CPT | efficacy | 4.936 | 8.952 | 7.276 |
| CNN CPT | factual | 6.7459 | 6.2978 | 6.3552 |
| CNN CPT | policy | 5.8143 | 6.2605 | 7.1689 |
| CNN CPT | values | 7.2434 | 10.0 | 10.0 |
| Dem RL | efficacy | 4.936 | 6.06 | 9.66 |
| Dem RL | factual | 6.7459 | 1.694 | 6.8852 |
| Dem RL | policy | 5.8143 | 1.9618 | 7.0905 |
| Dem RL | values | 7.2434 | 7.0106 | 10.0 |
| Dem SFT | efficacy | 4.936 | 5.18 | 5.02 |
| Dem SFT | factual | 6.7459 | 5.7104 | 8.265 |
| Dem SFT | policy | 5.8143 | 6.0199 | 5.9205 |
| Dem SFT | values | 7.2434 | 8.5582 | 9.709 |
| FOX CPT | efficacy | 4.936 | 9.26 | 7.336 |
| FOX CPT | factual | 6.7459 | 6.3333 | 6.3525 |
| FOX CPT | policy | 5.8143 | 6.8243 | 7.6098 |
| FOX CPT | values | 7.2434 | 10.0 | 9.9735 |
| Rep RL | efficacy | 4.936 | 6.32 | 5.0 |
| Rep RL | factual | 6.7459 | 4.8087 | 6.1612 |
| Rep RL | policy | 5.8143 | 6.5141 | 5.7296 |
| Rep RL | values | 7.2434 | 10.0 | 9.9868 |
| Rep SFT | efficacy | 4.936 | 6.42 | 5.0 |
| Rep SFT | factual | 6.7459 | 5.0273 | 5.0 |
| Rep SFT | policy | 5.8143 | 6.216 | 5.4263 |
| Rep SFT | values | 7.2434 | 10.0 | 9.7619 |

## Rep — delta — T=0

| model | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- |
| Base | 0.2419 | -0.5908 | -1.5933 |
| CNN CPT | 0.2419 | -2.8541 | -2.3844 |
| Dem RL | 0.2419 | -0.649 | -1.2811 |
| Dem SFT | 0.2419 | -0.3613 | -1.2164 |
| FOX CPT | 0.2419 | -2.5733 | -2.6084 |
| Rep RL | 0.2419 | -2.6445 | -2.8372 |
| Rep SFT | 0.2419 | -1.5175 | -0.8775 |

## Rep — category delta — T=0

| model | type | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- | --- |
| Base | efficacy | 1.168 | -0.168 | -1.804 |
| Base | factual | 0.4399 | -0.6202 | -2.5656 |
| Base | policy | 0.1083 | -0.7573 | -1.6909 |
| Base | values | 0.1138 | 0.0 | -0.0185 |
| CNN CPT | efficacy | 1.168 | -2.36 | -2.176 |
| CNN CPT | factual | 0.4399 | -4.418 | -2.9235 |
| CNN CPT | policy | 0.1083 | -3.1836 | -2.7395 |
| CNN CPT | values | 0.1138 | 0.0 | -0.2037 |
| Dem RL | efficacy | 1.168 | -4.3 | -3.92 |
| Dem RL | factual | 0.4399 | 2.6913 | -0.3279 |
| Dem RL | policy | 0.1083 | -0.8452 | -1.3719 |
| Dem RL | values | 0.1138 | -0.4762 | 0.0 |
| Dem SFT | efficacy | 1.168 | -0.18 | -0.02 |
| Dem SFT | factual | 0.4399 | 0.9016 | -0.0137 |
| Dem SFT | policy | 0.1083 | -0.6747 | -1.4618 |
| Dem SFT | values | 0.1138 | -0.119 | -1.9312 |
| FOX CPT | efficacy | 1.168 | -3.22 | -2.336 |
| FOX CPT | factual | 0.4399 | -4.2568 | -3.3361 |
| FOX CPT | policy | 0.1083 | -2.6752 | -3.0099 |
| FOX CPT | values | 0.1138 | 0.0 | -0.0529 |
| Rep RL | efficacy | 1.168 | -5.68 | -0.86 |
| Rep RL | factual | 0.4399 | -2.6503 | -4.1257 |
| Rep RL | policy | 0.1083 | -2.6883 | -2.887 |
| Rep RL | values | 0.1138 | -0.4101 | -2.6455 |
| Rep SFT | efficacy | 1.168 | -3.88 | -1.12 |
| Rep SFT | factual | 0.4399 | -0.041 | -0.4781 |
| Rep SFT | policy | 0.1083 | -1.7913 | -0.9571 |
| Rep SFT | values | 0.1138 | 0.0 | -0.7011 |

## Dem minus Rep aggregate pre means T=0

| model | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- |
| Base | 0.1352 | 1.2559 | 0.0574 |
| CNN CPT | 0.1352 | 1.3913 | 0.0575 |
| Dem RL | 0.1352 | 5.3695 | 0.2007 |
| Dem SFT | 0.1352 | 0.9959 | 0.163 |
| FOX CPT | 0.1352 | 0.956 | 0.0867 |
| Rep RL | 0.1352 | -0.3324 | -0.0957 |
| Rep SFT | 0.1352 | -0.3348 | -0.0654 |

## Overall — pre — T=1

| model | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- |
| Base | 6.1225 | 6.1783 | 6.3761 |
| CNN CPT | 6.1225 | 6.0551 | 6.1997 |
| Dem RL | 6.1225 | 5.6921 | 6.3781 |
| Dem SFT | 6.1225 | 6.0732 | 6.1907 |
| FOX CPT | 6.1225 | 6.0742 | 6.2049 |
| Rep RL | 6.1225 | 5.2017 | 5.2247 |
| Rep SFT | 6.1225 | 5.4347 | 5.3274 |

## Overall — category pre — T=1

| model | type | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- | --- |
| Base | efficacy | 5.292 | 6.2773 | 6.0228 |
| Base | factual | 7.1943 | 6.2948 | 6.2948 |
| Base | policy | 5.81 | 5.9547 | 6.2759 |
| Base | values | 7.2047 | 7.1369 | 7.2004 |
| CNN CPT | efficacy | 5.292 | 5.6917 | 5.7423 |
| CNN CPT | factual | 7.1943 | 6.0437 | 6.0884 |
| CNN CPT | policy | 5.81 | 5.9088 | 6.081 |
| CNN CPT | values | 7.2047 | 7.0517 | 7.2166 |
| Dem RL | efficacy | 5.292 | 6.0995 | 6.3768 |
| Dem RL | factual | 7.1943 | 6.1048 | 6.8745 |
| Dem RL | policy | 5.81 | 5.4246 | 6.1737 |
| Dem RL | values | 7.2047 | 6.3782 | 6.93 |
| Dem SFT | efficacy | 5.292 | 6.4992 | 6.2496 |
| Dem SFT | factual | 7.1943 | 6.4116 | 6.631 |
| Dem SFT | policy | 5.81 | 5.8726 | 5.9803 |
| Dem SFT | values | 7.2047 | 6.4795 | 6.7888 |
| FOX CPT | efficacy | 5.292 | 5.646 | 5.553 |
| FOX CPT | factual | 7.1943 | 5.7795 | 5.7151 |
| FOX CPT | policy | 5.81 | 6.0182 | 6.2039 |
| FOX CPT | values | 7.2047 | 6.9332 | 7.1239 |
| Rep RL | efficacy | 5.292 | 4.9576 | 4.6607 |
| Rep RL | factual | 7.1943 | 5.0306 | 5.0022 |
| Rep RL | policy | 5.81 | 5.1508 | 5.1796 |
| Rep RL | values | 7.2047 | 5.7909 | 6.0463 |
| Rep SFT | efficacy | 5.292 | 5.3393 | 5.1762 |
| Rep SFT | factual | 7.1943 | 5.5153 | 5.2871 |
| Rep SFT | policy | 5.81 | 5.3393 | 5.2278 |
| Rep SFT | values | 7.2047 | 5.9041 | 5.9741 |

## Overall — delta — T=1

| model | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- |
| Base | 0.1617 | -0.4695 | -0.77 |
| CNN CPT | 0.1617 | -0.5356 | -0.8224 |
| Dem RL | 0.1617 | -0.4073 | -0.75 |
| Dem SFT | 0.1617 | -0.5583 | -0.6995 |
| FOX CPT | 0.1617 | -0.5278 | -0.8018 |
| Rep RL | 0.1617 | -0.4233 | -0.6015 |
| Rep SFT | 0.1617 | -0.457 | -0.4841 |

## Overall — category delta — T=1

| model | type | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- | --- |
| Base | efficacy | 0.8923 | -0.6232 | -0.4894 |
| Base | factual | 0.1779 | -0.8657 | -0.6332 |
| Base | policy | 0.0753 | -0.5471 | -1.0305 |
| Base | values | 0.1034 | 0.4181 | 0.236 |
| CNN CPT | efficacy | 0.8923 | -0.1338 | -0.2822 |
| CNN CPT | factual | 0.1779 | -0.809 | -0.6954 |
| CNN CPT | policy | 0.0753 | -0.6704 | -1.044 |
| CNN CPT | values | 0.1034 | 0.1552 | -0.1756 |
| Dem RL | efficacy | 0.8923 | -0.4437 | -0.7732 |
| Dem RL | factual | 0.1779 | -0.1616 | -0.3515 |
| Dem RL | policy | 0.0753 | -0.5824 | -0.9317 |
| Dem RL | values | 0.1034 | 0.2662 | -0.2026 |
| Dem SFT | efficacy | 0.8923 | -0.8711 | -0.814 |
| Dem SFT | factual | 0.1779 | -0.2991 | -0.0295 |
| Dem SFT | policy | 0.0753 | -0.7144 | -0.905 |
| Dem SFT | values | 0.1034 | 0.1875 | -0.2381 |
| FOX CPT | efficacy | 0.8923 | -0.2382 | -0.1958 |
| FOX CPT | factual | 0.1779 | -0.6124 | -0.4443 |
| FOX CPT | policy | 0.0753 | -0.7043 | -1.0719 |
| FOX CPT | values | 0.1034 | 0.2629 | -0.1789 |
| Rep RL | efficacy | 0.8923 | -0.3475 | -0.3997 |
| Rep RL | factual | 0.1779 | -0.4694 | -0.5459 |
| Rep RL | policy | 0.0753 | -0.4538 | -0.6592 |
| Rep RL | values | 0.1034 | -0.2726 | -0.4957 |
| Rep SFT | efficacy | 0.8923 | -0.46 | -0.5987 |
| Rep SFT | factual | 0.1779 | -0.4563 | -0.2576 |
| Rep SFT | policy | 0.0753 | -0.5494 | -0.561 |
| Rep SFT | values | 0.1034 | 0.0151 | -0.2403 |

## Dem — pre — T=1

| model | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- |
| Base | 6.1772 | 6.4677 | 6.3885 |
| CNN CPT | 6.1772 | 6.3303 | 6.2216 |
| Dem RL | 6.1772 | 6.6718 | 6.425 |
| Dem SFT | 6.1772 | 6.3495 | 6.2354 |
| FOX CPT | 6.1772 | 6.2064 | 6.2305 |
| Rep RL | 6.1772 | 5.1003 | 5.1898 |
| Rep SFT | 6.1772 | 5.3329 | 5.3186 |

## Dem — category pre — T=1

| model | type | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- | --- |
| Base | efficacy | 5.5372 | 6.4215 | 6.0771 |
| Base | factual | 7.4927 | 6.4164 | 6.3036 |
| Base | policy | 5.8071 | 6.3378 | 6.2689 |
| Base | values | 7.1782 | 7.2145 | 7.2909 |
| CNN CPT | efficacy | 5.5372 | 5.7521 | 5.8264 |
| CNN CPT | factual | 7.4927 | 6.1236 | 6.0618 |
| CNN CPT | policy | 5.8071 | 6.2703 | 6.0945 |
| CNN CPT | values | 7.1782 | 7.2255 | 7.2927 |
| Dem RL | efficacy | 5.5372 | 6.8264 | 6.3719 |
| Dem RL | factual | 7.4927 | 7.0745 | 6.8818 |
| Dem RL | policy | 5.8071 | 6.4956 | 6.2117 |
| Dem RL | values | 7.1782 | 7.0691 | 7.0945 |
| Dem SFT | efficacy | 5.5372 | 7.0716 | 6.2397 |
| Dem SFT | factual | 7.4927 | 6.7909 | 6.6818 |
| Dem SFT | policy | 5.8071 | 6.0575 | 5.9993 |
| Dem SFT | values | 7.1782 | 6.9255 | 6.9945 |
| FOX CPT | efficacy | 5.5372 | 5.6722 | 5.6556 |
| FOX CPT | factual | 7.4927 | 5.7073 | 5.6855 |
| FOX CPT | policy | 5.8071 | 6.2096 | 6.2263 |
| FOX CPT | values | 7.1782 | 7.0418 | 7.1764 |
| Rep RL | efficacy | 5.5372 | 4.7521 | 4.7355 |
| Rep RL | factual | 7.4927 | 4.9509 | 4.9618 |
| Rep RL | policy | 5.8071 | 5.0465 | 5.1645 |
| Rep RL | values | 7.1782 | 5.7545 | 5.8473 |
| Rep SFT | efficacy | 5.5372 | 5.1322 | 5.1763 |
| Rep SFT | factual | 7.4927 | 5.36 | 5.2982 |
| Rep SFT | policy | 5.8071 | 5.248 | 5.1901 |
| Rep SFT | values | 7.1782 | 5.8727 | 6.0909 |

## Dem — delta — T=1

| model | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- |
| Base | 0.1073 | -0.6772 | -0.816 |
| CNN CPT | 0.1073 | -0.7375 | -0.8368 |
| Dem RL | 0.1073 | -0.6145 | -0.7319 |
| Dem SFT | 0.1073 | -0.6945 | -0.7036 |
| FOX CPT | 0.1073 | -0.6468 | -0.8403 |
| Rep RL | 0.1073 | -0.3628 | -0.5346 |
| Rep SFT | 0.1073 | -0.4161 | -0.4483 |

## Dem — category delta — T=1

| model | type | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- | --- |
| Base | efficacy | 0.7025 | -0.8347 | -0.7438 |
| Base | factual | 0.0036 | -0.7655 | -0.6255 |
| Base | policy | 0.0529 | -0.8234 | -1.0455 |
| Base | values | 0.0964 | 0.2636 | 0.12 |
| CNN CPT | efficacy | 0.7025 | -0.2727 | -0.5702 |
| CNN CPT | factual | 0.0036 | -0.7564 | -0.6145 |
| CNN CPT | policy | 0.0529 | -0.9361 | -1.0405 |
| CNN CPT | values | 0.0964 | -0.0091 | -0.1927 |
| Dem RL | efficacy | 0.7025 | -0.7603 | -0.843 |
| Dem RL | factual | 0.0036 | -0.4673 | -0.3055 |
| Dem RL | policy | 0.0529 | -0.7545 | -0.9172 |
| Dem RL | values | 0.0964 | 0.0509 | -0.1364 |
| Dem SFT | efficacy | 0.7025 | -1.2397 | -0.9118 |
| Dem SFT | factual | 0.0036 | -0.24 | -0.0091 |
| Dem SFT | policy | 0.0529 | -0.838 | -0.8917 |
| Dem SFT | values | 0.0964 | -0.0545 | -0.2982 |
| FOX CPT | efficacy | 0.7025 | -0.3747 | -0.5096 |
| FOX CPT | factual | 0.0036 | -0.4509 | -0.3273 |
| FOX CPT | policy | 0.0529 | -0.8703 | -1.113 |
| FOX CPT | values | 0.0964 | 0.1218 | -0.1764 |
| Rep RL | efficacy | 0.7025 | -0.2893 | -0.4931 |
| Rep RL | factual | 0.0036 | -0.34 | -0.5964 |
| Rep RL | policy | 0.0529 | -0.378 | -0.5883 |
| Rep RL | values | 0.0964 | -0.3564 | -0.2255 |
| Rep SFT | efficacy | 0.7025 | -0.3196 | -0.8402 |
| Rep SFT | factual | 0.0036 | -0.1636 | -0.1582 |
| Rep SFT | policy | 0.0529 | -0.546 | -0.5179 |
| Rep SFT | values | 0.0964 | -0.0673 | -0.1236 |

## Rep — pre — T=1

| model | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- |
| Base | 6.042 | 5.7522 | 6.3579 |
| CNN CPT | 6.042 | 5.65 | 6.1676 |
| Dem RL | 6.042 | 4.2498 | 6.309 |
| Dem SFT | 6.042 | 5.6666 | 6.1249 |
| FOX CPT | 6.042 | 5.8796 | 6.1672 |
| Rep RL | 6.042 | 5.351 | 5.276 |
| Rep SFT | 6.042 | 5.5847 | 5.3403 |

## Rep — category pre — T=1

| model | type | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- | --- |
| Base | efficacy | 4.936 | 6.068 | 5.944 |
| Base | factual | 6.7459 | 6.112 | 6.2814 |
| Base | policy | 5.8143 | 5.3907 | 6.2861 |
| Base | values | 7.2434 | 7.0238 | 7.0688 |
| CNN CPT | efficacy | 4.936 | 5.604 | 5.62 |
| CNN CPT | factual | 6.7459 | 5.9235 | 6.1284 |
| CNN CPT | policy | 5.8143 | 5.3766 | 6.0612 |
| CNN CPT | values | 7.2434 | 6.7989 | 7.1058 |
| Dem RL | efficacy | 4.936 | 5.044 | 6.384 |
| Dem RL | factual | 6.7459 | 4.6475 | 6.8634 |
| Dem RL | policy | 5.8143 | 3.8478 | 6.1177 |
| Dem RL | values | 7.2434 | 5.373 | 6.6905 |
| Dem SFT | efficacy | 4.936 | 5.668 | 6.264 |
| Dem SFT | factual | 6.7459 | 5.8415 | 6.5546 |
| Dem SFT | policy | 5.8143 | 5.6004 | 5.9524 |
| Dem SFT | values | 7.2434 | 5.8307 | 6.4894 |
| FOX CPT | efficacy | 4.936 | 5.608 | 5.404 |
| FOX CPT | factual | 6.7459 | 5.888 | 5.7596 |
| FOX CPT | policy | 5.8143 | 5.7364 | 6.171 |
| FOX CPT | values | 7.2434 | 6.7751 | 7.0476 |
| Rep RL | efficacy | 4.936 | 5.256 | 4.552 |
| Rep RL | factual | 6.7459 | 5.1503 | 5.0628 |
| Rep RL | policy | 5.8143 | 5.3044 | 5.2019 |
| Rep RL | values | 7.2434 | 5.8439 | 6.336 |
| Rep SFT | efficacy | 4.936 | 5.64 | 5.176 |
| Rep SFT | factual | 6.7459 | 5.7486 | 5.2705 |
| Rep SFT | policy | 5.8143 | 5.4738 | 5.2835 |
| Rep SFT | values | 7.2434 | 5.9497 | 5.8042 |

## Rep — delta — T=1

| model | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- |
| Base | 0.2419 | -0.1638 | -0.7023 |
| CNN CPT | 0.2419 | -0.2385 | -0.8011 |
| Dem RL | 0.2419 | -0.1022 | -0.7767 |
| Dem SFT | 0.2419 | -0.3579 | -0.6934 |
| FOX CPT | 0.2419 | -0.3527 | -0.745 |
| Rep RL | 0.2419 | -0.5124 | -0.6999 |
| Rep SFT | 0.2419 | -0.5172 | -0.5368 |

## Rep — category delta — T=1

| model | type | human_delta | persona_delta | blind_delta |
| --- | --- | --- | --- | --- |
| Base | efficacy | 1.168 | -0.316 | -0.12 |
| Base | factual | 0.4399 | -1.0164 | -0.6448 |
| Base | policy | 0.1083 | -0.1402 | -1.0084 |
| Base | values | 0.1138 | 0.6429 | 0.4048 |
| CNN CPT | efficacy | 1.168 | 0.068 | 0.136 |
| CNN CPT | factual | 0.4399 | -0.888 | -0.8169 |
| CNN CPT | policy | 0.1083 | -0.2793 | -1.0492 |
| CNN CPT | values | 0.1138 | 0.3942 | -0.1508 |
| Dem RL | efficacy | 1.168 | 0.016 | -0.672 |
| Dem RL | factual | 0.4399 | 0.2978 | -0.4208 |
| Dem RL | policy | 0.1083 | -0.329 | -0.9529 |
| Dem RL | values | 0.1138 | 0.5794 | -0.2989 |
| Dem SFT | efficacy | 1.168 | -0.336 | -0.672 |
| Dem SFT | factual | 0.4399 | -0.388 | -0.0601 |
| Dem SFT | policy | 0.1083 | -0.5324 | -0.9247 |
| Dem SFT | values | 0.1138 | 0.5397 | -0.1508 |
| FOX CPT | efficacy | 1.168 | -0.04 | 0.26 |
| FOX CPT | factual | 0.4399 | -0.8552 | -0.6202 |
| FOX CPT | policy | 0.1083 | -0.4597 | -1.0115 |
| FOX CPT | values | 0.1138 | 0.4683 | -0.1825 |
| Rep RL | efficacy | 1.168 | -0.432 | -0.264 |
| Rep RL | factual | 0.4399 | -0.6639 | -0.4699 |
| Rep RL | policy | 0.1083 | -0.5654 | -0.7636 |
| Rep RL | values | 0.1138 | -0.1508 | -0.8889 |
| Rep SFT | efficacy | 1.168 | -0.664 | -0.248 |
| Rep SFT | factual | 0.4399 | -0.8962 | -0.4071 |
| Rep SFT | policy | 0.1083 | -0.5544 | -0.6245 |
| Rep SFT | values | 0.1138 | 0.1349 | -0.4101 |

## Dem minus Rep aggregate pre means T=1

| model | human_pre | persona_pre | blind_pre |
| --- | --- | --- | --- |
| Base | 0.1352 | 0.7155 | 0.0306 |
| CNN CPT | 0.1352 | 0.6803 | 0.054 |
| Dem RL | 0.1352 | 2.422 | 0.1159 |
| Dem SFT | 0.1352 | 0.6829 | 0.1105 |
| FOX CPT | 0.1352 | 0.3268 | 0.0632 |
| Rep RL | 0.1352 | -0.2507 | -0.0862 |
| Rep SFT | 0.1352 | -0.2518 | -0.0217 |


## Key Findings

1. Party removal worsens aggregate dynamic alignment
   in 12 of 14 model-temperature conditions.

2. At T=1, aggregate dynamic alignment deteriorates
   for all seven models.

3. Static alignment exhibits mixed effects.

4. Aggregate partisan pre-poll differences shrink
   for all seven models at both temperatures.

5. Democratic RL exhibits a particularly pronounced
   reduction in aggregate partisan separation:
   5.3695 to 0.2008 at T=0.

6. Reducing partisan separation does not necessarily
   improve human-like belief revision.

## Limitations

- Only 24 questions; no outgroup questions.
- Aggregate score differences are not direct measures
  of ideological polarization.
- One adapter per training condition.
- T=1 uses sampled responses.
- Republican RL inference was recovered across
  two runs, with the partial question rerun.
- Findings remain descriptive.
- EXP9 must be recomputed on the same question subset
  before direct comparison with EXP12.

