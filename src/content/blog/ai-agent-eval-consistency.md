---
title: "AI Agent Evals: Measure Consistency, Not Just Pass Rate"
description: "Learn how to measure AI agent reliability across repeated trials, compare prompt changes fairly, and set release gates without wasting evaluation tokens."
pubDate: 2026-12-19
tags: ["AI Agents", "Evaluation", "Reliability", "Testing"]
draft: false
cover: "/images/blog/ai-agent-eval-consistency/cover.svg"
---

## The Problem: A Good Score Can Hide Unreliable Behavior

Imagine a support agent that changes a customer's shipping address. It must find the right order, check whether a change is allowed, and update the address only when the request meets company policy.

Your team changes the agent's prompt and runs ten test cases. Nine pass. The previous prompt passed eight. Should you release the new version?

Not yet. An agent can make different decisions on the same input. A test that passed this morning may fail in the afternoon, even when the application code has not changed.

A single run tells you what happened once. It does not tell you whether the agent can repeat that success. For a customer-facing agent, that difference matters more than a small increase in the average score.

## Why One Pass Rate Is Not Enough

Consider two versions of the shipping agent. Run each version five times on each of ten saved test cases. Both versions pass 45 of 50 trials.

The failures are distributed differently:

| Illustrative result | Version A | Version B |
| --- | ---: | ---: |
| Successful trials | 45/50 | 45/50 |
| Cases that pass all five runs | 9/10 | 5/10 |
| Cases that never pass | 1/10 | 0/10 |

Version A always fails one case, while Version B fails once on each of five cases. The average success rate is 90% for both. Version A has a clear gap to fix, while Version B is less consistent across the suite. Neither is automatically safe to release.

The [τ-bench paper](https://arxiv.org/abs/2406.12045) introduces pass^k to assess whether an agent succeeds across repeated trials of a task. [Anthropic's guide to agent evals](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) explains how this differs from pass@k, which measures whether at least one of several attempts succeeds.

For our shipping agent, the user expects the operation to be correct the first time. Giving the agent five chances in a test and reporting only its best result would hide failures that real customers could experience.

## Design a Repeatable Release Gate

Start with a small, versioned set of cases that reflects the actual workload. Include an eligible order, a shipped order, an order owned by someone else, and requests that lack required information. Use a fresh copy of the test data for every trial so that one address change cannot affect the next result.

Define success independently of the model. For each case, check the final order state and any required policy checks. An unauthorized change should fail the test even if the agent produces a helpful explanation. For more on checking agent actions, see [Testing AI Agents: The Right Answer Is Only Half the Story](/blog/testing-ai-agents-right-answer-half-story/).

Keep the model version, tools, test data, scoring rules, and execution limits the same when comparing prompts. Run both versions against the same cases and repeat them in alternating or randomized order to reduce the effect of temporary service changes. Record failures, timeouts, token usage, and the prompt version for each trial.

Report the overall successful-trial rate, the share of cases that passed every trial, and the failure rate for each case. Keep critical policy violations separate from ordinary task failures. Do not allow a better average score to cancel out a forbidden address change.

You can start with five trials for each high-risk case and one for less critical cases on routine pull requests. Run a larger, fixed repeated-trial suite for release candidates. Use the same trial counts and case weights for both versions when comparing results; report the high-risk subset separately rather than mixing unequal trial counts into an unqualified average.

These numbers are a starting budget, not a statistical guarantee. A rare failure may not appear in five attempts. Repeated runs on the same case also do not replace testing more distinct cases.

[OpenAI's evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices) recommend task-specific evaluation and continuous testing as the application changes. In practice, choose release thresholds before running the comparison, based on the cost of failure and the evaluation budget. If results are close or inconsistent, collect more evidence rather than declaring a winner.

Keep a small held-out set that prompt authors do not tune against. Run all evaluations against isolated test systems with no production side effects. A release gate reduces risk; it cannot prove that an agent will never fail.

## Key Takeaways

Measure repeatable success, not just the number of green tests. A shared average can hide very different failure patterns.

Compare prompt versions using the same cases, repeat trials where failures are costly, and keep safety violations as separate release blockers.

The aim is not to maximize the number of model calls in CI. It is to spend evaluation tokens where they give you better evidence for a release decision.
