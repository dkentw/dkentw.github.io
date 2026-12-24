---
title: "LLM Model Routing: When Smaller Models Are Enough"
description: "Design an LLM routing policy that measures answer quality, inference cost, and latency, then sends difficult support requests to a stronger model."
pubDate: 2026-12-23
tags: ["LLM","Model Routing","Evaluation","Performance"]
draft: false
cover: "/images/blog/llm-model-routing/cover.svg"
---

## The Problem: Every Request Gets the Same Model

A support assistant receives requests to explain return policies. Many are simple. A customer wants the return window for a common product, and the retrieved policy contains a direct answer. Other requests depend on the sale date, product category, and an exception that conflicts with the usual rule.

Sending every request to a larger model makes capacity planning easy, but it spends the same class of inference on both cases. Sending every request to a smaller model saves money at the risk of misleading customers on exceptions. The engineering decision is where a smaller model has earned enough trust to handle a request.

## Choose a Routing Rule You Can Test

A router chooses a model before inference. A cascade runs a first model and can ask a second model to retry based on a verifier or another signal. [RouteLLM](https://arxiv.org/abs/2406.18665) studies routing with preference data, [FrugalGPT](https://arxiv.org/abs/2305.05176) studies cascades, and [A Unified Approach to Routing and Cascading for LLMs](https://arxiv.org/abs/2410.10347) examines how the two approaches relate. These studies give you strategies to test. Their results do not establish a threshold for your support traffic.

Start with request features you already have. For example, route questions with one current, directly relevant policy and no exception indicators to the smaller model. Route conflicting policy excerpts and exception cases to a stronger model. If the needed evidence is missing, ask a clarifying question or send the case to a support agent. A larger model cannot supply an internal policy that retrieval failed to return.

## Evaluate the Policy on Real Cases

Build a labelled set of support questions with their expected answers, supporting policy passages, and consequences of a wrong answer. Separate common questions from exceptions and keep a test set that was not used to choose the rule. Ask reviewers to mark whether the answer cites the right policy and applies it correctly. Judge each model against the same criteria and give both models the same retrieved evidence.

Compare three policies on that test set: always use the smaller model, always use the stronger model, and apply your routing rule. Record the false acceptance rate for exceptions, the overall answer pass rate, cost per accepted answer, and p95 latency. Track the fraction routed to each model and include clarification and review rates. Aggregate accuracy can hide a policy that serves common questions well but fails at the expensive edge cases.

Here is a hypothetical example. If 80 out of 100 requests take the smaller path at one cost unit and 20 take the stronger path at four units, model spend is 160 units. Always using the stronger model would cost 400 units under the same assumptions. Those totals omit router overhead and retries. Measure those costs in the real system and calculate quality on the same traffic before drawing a conclusion.

Roll out the rule on a small portion of traffic after offline checks. Keep model versions and policy documents in your evaluation record. A change in traffic mix or retrieval quality can invalidate the rule even when the model names stay the same. Review escalations and a sample of accepted smaller-model answers regularly. Use repeat trials when answers vary, as described in [AI Agent Evals: Measure Consistency, Not Just Pass Rate](/blog/ai-agent-eval-consistency/).

## Key Takeaways

Start with a transparent rule based on evidence quality and failure cost. Compare routing against both single-model baselines on held-out examples. Keep the smaller route only where it meets the quality target without creating an unacceptable review burden or latency tail.
