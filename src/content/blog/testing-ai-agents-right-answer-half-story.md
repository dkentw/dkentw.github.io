---
title: "Testing AI Agents: The Right Answer Is Only Half the Story"
description: "Learn how to evaluate AI agents beyond the final answer. Check tool calls, execution traces, and reliability with practical tests."
pubDate: 2026-12-01
tags: ["AI"]
draft: false
---

*An AI agent can answer a question correctly and still make poor decisions along the way. Let's look at how to test both the answer and the process.*

## The Problem: A Correct Answer Can Hide a Bad Process

Imagine you have built an AI agent to investigate production incidents.

A developer asks: *Why did our payment service fail this morning?*

The agent checks the logs and replies: *The database connection pool reached its limit, causing payment requests to fail.*

The answer is correct. Your test passes.

But what if the agent made 15 unnecessary API calls? What if it accessed unrelated customer records? Or what if it found a database error but never checked whether that error caused the incident?

The final answer alone cannot tell us whether the agent behaved correctly.

Traditional software usually follows a more predictable path. AI agents can choose tools, make decisions, and change their approach during execution.

Two runs can produce the same answer while following very different paths.

**My recommendation: Test both what the agent produces and how it gets there.**

## Why Output-Based Testing Is Not Enough

Consider an AI agent that helps customers check their orders. A user asks: *Has my order shipped?*

Two agents return the same answer: *Yes, your order has shipped.*

However, their behavior is different. **Agent A** calls `get_order_status()` once and returns the result.

**Agent B** searches the customer profile, retrieves all recent orders, and calls `get_order_status()` three times before answering.

Both agents complete the task, but Agent B uses more resources and accesses unnecessary information. If our tests only check the answer, both agents pass.

We need to examine the execution trace as well. An execution trace records the steps an agent takes, including tool calls and their results.

The [OpenAI Agents SDK tracing documentation](https://openai.github.io/openai-agents-python/tracing/) describes how traces capture model activity, tool calls, and other events. These records can help developers understand where an agent made a poor decision.

## A Practical Way to Test Agent Behavior

We can build a simple evaluation pipeline using two types of checks: **rule-based tests** for behavior we can measure directly, and **LLM-based evaluation** for results that require judgment.

Here's how they work together.

<figure><img src="https://blog.kentstack.me/wp-content/uploads/2026/12/kentstack-agent-evaluation-flow-5.png" alt="AI agent evaluation flow: a test case runs through an agent and produces a trace, which is checked by rules and an LLM judge before the final evaluation result." /><figcaption>Agent evaluation flow: rule checks and an LLM judge both review the execution trace.</figcaption></figure>

The agent processes a test case. We collect its execution trace, then evaluate the result and behavior. Rule-based tests check clear requirements, such as tool permissions, call limits, and response formats.

An LLM judge can review whether the explanation is accurate, clear, and useful. Both [OpenAI's agent evaluation guidance](https://developers.openai.com/api/docs/guides/agent-evals) and [Anthropic's agent evaluation research](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) describe evaluating workflows with structured checks.

### Start With Simple Python Tests

Suppose our order-status agent produces this trace:

```python
trace = {
    "tool_calls": [
        "get_order_status",
        "search_customers",
        "get_order_status",
    ],
    "answer": "Your order has shipped."
}
```

We can validate its behavior with a small test:

```python
def test_order_agent(trace):
    calls = trace["tool_calls"]

    assert calls == ["get_order_status"]
    assert trace["answer"]
```

The test fails because the agent used an unnecessary tool and repeated the status lookup. This is useful because we can detect the problem without making another LLM request.

It also makes failures easy to explain. The test tells us exactly which behavior violated our expectations.

For questions that cannot be expressed as simple rules, an LLM judge can help. For example, it might review whether an incident report explains the root cause using enough evidence.

However, LLM judges can make mistakes too. Their scores should be checked against human-reviewed examples. *The code above is illustrative and has not been executed as part of this article.*

### Make the Evaluation Pipeline Practical

You do not need an expensive evaluation framework to get started. I recommend unit tests with mocked tools on every pull request, a small agent evaluation suite on every pull request, a full evaluation dataset nightly, and real API integration tests before release.

Mocking tools helps make tests predictable and keeps costs low. Real model calls remain important because they reveal behavior that mocks cannot reproduce.

Track task success, invalid tool usage, and cost per successful task. These metrics give you a clearer picture of reliability than answer accuracy alone.

## Key Takeaways

A correct response does not always mean an AI agent behaved correctly. For production systems, I recommend three practices:

1. **Check the result.** Did the agent solve the user's problem?
2. **Check the process.** Did it use the right tools and avoid unnecessary actions?
3. **Keep evaluation simple.** Start with rule-based checks, then add LLM evaluation where it provides value.

The goal is not to create the most complicated testing framework. **The goal is to build an agent whose behavior we can understand, measure, and trust.**

### References

- [OpenAI — Evaluate Agent Workflows](https://developers.openai.com/api/docs/guides/agent-evals)
- [OpenAI — Agents SDK Tracing](https://openai.github.io/openai-agents-python/tracing/)
- [Anthropic — Demystifying Evals for AI Agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)
