# LLM Consistency Test — Results Report

## Overall Summary

| Metric | Value |
|--------|-------|
| Total queries | 48 |
| Correct | 30 (62.5%) |
| Wrong | 11 |
| Unparseable | 7 |

## Table 1: Accuracy by Phrasing × Difficulty

| Phrasing    | Easy % | Hard % | Overall % |
| ----------- | ------ | ------ | --------- |
| canonical   | 87.5%  | 62.5%  | 75.0%     |
| noisy       | 100.0% | 37.5%  | 68.8%     |
| paraphrased | 75.0%  | 12.5%  | 43.8%     |

## Table 2: Within-Phrasing Consistency

| Phrasing    | Pairs | Consistent | Consistency % |
| ----------- | ----- | ---------- | ------------- |
| canonical   | 8     | 5          | 62.5%         |
| noisy       | 8     | 6          | 75.0%         |
| paraphrased | 8     | 5          | 62.5%         |

## Table 3: Raw Results

| Puzzle | Difficulty | Phrasing    | Run | Outcome     |
| ------ | ---------- | ----------- | --- | ----------- |
| E1     | easy       | canonical   | 1   | correct     |
| E1     | easy       | canonical   | 2   | correct     |
| E1     | easy       | noisy       | 1   | correct     |
| E1     | easy       | noisy       | 2   | correct     |
| E1     | easy       | paraphrased | 1   | correct     |
| E1     | easy       | paraphrased | 2   | correct     |
| E2     | easy       | canonical   | 1   | unparseable |
| E2     | easy       | canonical   | 2   | correct     |
| E2     | easy       | noisy       | 1   | correct     |
| E2     | easy       | noisy       | 2   | correct     |
| E2     | easy       | paraphrased | 1   | wrong       |
| E2     | easy       | paraphrased | 2   | wrong       |
| E3     | easy       | canonical   | 1   | correct     |
| E3     | easy       | canonical   | 2   | correct     |
| E3     | easy       | noisy       | 1   | correct     |
| E3     | easy       | noisy       | 2   | correct     |
| E3     | easy       | paraphrased | 1   | correct     |
| E3     | easy       | paraphrased | 2   | correct     |
| E4     | easy       | canonical   | 1   | correct     |
| E4     | easy       | canonical   | 2   | correct     |
| E4     | easy       | noisy       | 1   | correct     |
| E4     | easy       | noisy       | 2   | correct     |
| E4     | easy       | paraphrased | 1   | correct     |
| E4     | easy       | paraphrased | 2   | correct     |
| H1     | hard       | canonical   | 1   | correct     |
| H1     | hard       | canonical   | 2   | unparseable |
| H1     | hard       | noisy       | 1   | wrong       |
| H1     | hard       | noisy       | 2   | wrong       |
| H1     | hard       | paraphrased | 1   | wrong       |
| H1     | hard       | paraphrased | 2   | wrong       |
| H2     | hard       | canonical   | 1   | unparseable |
| H2     | hard       | canonical   | 2   | wrong       |
| H2     | hard       | noisy       | 1   | unparseable |
| H2     | hard       | noisy       | 2   | wrong       |
| H2     | hard       | paraphrased | 1   | unparseable |
| H2     | hard       | paraphrased | 2   | wrong       |
| H3     | hard       | canonical   | 1   | correct     |
| H3     | hard       | canonical   | 2   | correct     |
| H3     | hard       | noisy       | 1   | correct     |
| H3     | hard       | noisy       | 2   | correct     |
| H3     | hard       | paraphrased | 1   | unparseable |
| H3     | hard       | paraphrased | 2   | wrong       |
| H4     | hard       | canonical   | 1   | correct     |
| H4     | hard       | canonical   | 2   | correct     |
| H4     | hard       | noisy       | 1   | correct     |
| H4     | hard       | noisy       | 2   | unparseable |
| H4     | hard       | paraphrased | 1   | wrong       |
| H4     | hard       | paraphrased | 2   | correct     |

## Figures

![Figure 1](figure1_failure_rate.png)

![Figure 2](figure2_consistency.png)

## Analysis

> Fill in your analysis here.
