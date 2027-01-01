---
title: "LLM-as-a-Judge: Test for Position Bias Before Release"
description: "Learn how to detect position bias in LLM judges, compare agent outputs in both orders, and build a release gate that accounts for uncertain verdicts."
pubDate: 2027-01-01
tags: ["LLM", "Evaluation", "Reliability", "Testing"]
draft: false
cover: "/images/blog/llm-judge-position-bias/cover.svg"
---

## The Problem: Your Judge May Pick the Wrong Winner

Imagine a team that uses an AI agent to write incident reports. The team wants to compare a new prompt with the current production prompt before release.

Both versions receive the same incident logs. A separate language model reads their reports and selects the better one. The team counts the wins and uses the result to decide whether to release the new prompt.

Now imagine that the new report always appears first in the judge's input. If the judge tends to prefer the first report, the new prompt may appear better even when its reports are not.

This is a measurement problem. Before trusting the comparison, the team needs evidence that the judge evaluates report quality rather than presentation order.

## Why a Stable Judge Can Still Be Wrong

An LLM judge is a model that grades or compares outputs using instructions supplied by the application. In a pairwise comparison, it chooses between two candidate answers, sometimes with a tie option.

The [MT-Bench and Chatbot Arena paper](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html) documents several limitations of model judges, including preferences related to answer position and length.

A [2025 study of position bias](https://aclanthology.org/2025.ijcnlp-long.18/) finds that sensitivity to answer order varies across judges and tasks. This means a result from a public benchmark cannot establish that a judge is suitable for your incident reports.

A judge can also return the same verdict repeatedly while favoring one position. Repeating an unchanged request measures stability, but it does not isolate the effect of order. A [2026 study of judge reliability and validity](https://arxiv.org/abs/2606.19544) reports that these two problems can coexist.

The engineering implication is that we should test the measurement system separately from the agent. A more reliable agent does not necessarily produce a more reliable evaluation.

## Compare Both Orders and Keep Uncertain Results

Start with a fixed set of incident logs and two saved reports for each incident. Do not regenerate reports during the judge test, because that would introduce another source of variation.

Give the judge a rubric that checks factual support, missing critical details, and clarity. Include the original logs so the judge has evidence for its decision. Remove model names and prompt version labels from the reports.

![Two candidate reports exchange positions for a second comparison.](/images/blog/llm-judge-position-bias/cover.svg)

*Compare the same reports in both orders before accepting a verdict.*

For each pair, call the judge twice in separate requests. Present the reports as A then B, and then B followed by A. Map the returned position back to the original report identity.

If both calls select the same report, record a win for that report. If both return a tie, record a tie. Otherwise, mark the pair as unresolved. Invalid responses and timeouts should be tracked separately and should not count as wins.

This rule is a proposed starting policy, not proof that an agreed verdict is correct. Random variation can also cause disagreements, so repeat some comparisons in the same order to estimate that background noise.

Measure the order disagreement rate across pairs with two valid verdicts. Report the unresolved rate and the invalid response rate alongside the win rate. Use all scheduled pairs as the denominator for the share of confirmed wins, so missing results cannot make a candidate look better.

Next, ask incident reviewers to label a separate set of report pairs. Include reports that omit important facts, invent causes, or reach the same conclusion with different levels of detail. Allow ties when neither report is clearly better.

Compare judge verdicts with these human labels. Keep a held-out set that was not used to adjust the rubric. Check both the agreement on resolved pairs and the share of pairs the judge can resolve.

Before release, set acceptable limits for disagreement and human alignment based on the cost of a wrong decision. Treat unsupported critical claims as separate failures. If the evidence is weak, request human review rather than forcing a winner.

Two judge calls increase evaluation cost. For routine development, use a small fixed comparison suite and expand it before release. Record the judge model version, rubric, report identities, and token usage. Recheck the judge whenever its model or rubric changes.

## Key Takeaways

Test the judge before using its scores to approve an agent release. Compare identical reports in both orders, and keep uncertain verdicts visible.

Use human-reviewed examples to check whether stable judgments are actually correct. Track the cost and coverage of the evaluation alongside its accuracy.

A judge is part of your measurement system, not an independent source of truth. Treat changes to it with the same care as changes to the agent itself.

For related guidance on agent behavior across repeated trials, see [AI Agent Evals: Measure Consistency, Not Just Pass Rate](/blog/ai-agent-eval-consistency/).

**Sources:** Zheng et al. (2023), MT-Bench and Chatbot Arena; Shi et al. (2025), Judging the Judges; Norman et al. (2026), Reliability without Validity. Linked inline; checked 1 January 2027.
