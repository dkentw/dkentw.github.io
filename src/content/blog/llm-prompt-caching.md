---
title: "LLM Prompt Caching: Design Your Prompts for Reuse"
description: "Learn how to structure AI agent prompts for cache reuse, reduce repeated inference computation, and measure cost savings without sacrificing response quality."
pubDate: 2026-12-09
tags: ["LLM", "AI Agents", "Performance", "Architecture"]
draft: false
cover: "/images/blog/llm-prompt-caching/cover.svg"
---

An AI agent can send thousands of input tokens to a model on every request. Much of that input may be identical across requests. Yet the application often treats every prompt as something completely new.

Prompt caching offers a different approach. Instead of removing useful context, we can design prompts so that the inference engine can reuse previous computation.

## The Problem: Paying for the Same Context

Consider a customer support agent that handles refund requests. Every request includes company policies, tool definitions, conversation rules, and customer information.

The policies rarely change. The customer information changes with every request.

Suppose the agent sends 8,000 tokens of shared context and 2,000 tokens of request-specific context. Across 100 requests, the application sends one million input tokens.

Reducing the shared context might lower costs, but it could also remove important instructions. Switching to a smaller model might affect the agent's ability to solve complex cases.

There is another option: keep the necessary context and make its structure more predictable.

## Why Prompt Order Matters

LLM inference involves two main stages: prefill and decoding.

During prefill, the model processes input tokens and creates internal attention states. During decoding, it uses those states to generate new tokens.

These states are stored in a key-value cache, commonly called a KV cache. Research on [PagedAttention](https://arxiv.org/abs/2309.06180) shows how inference engines can manage and share this memory more efficiently.

Prefix caching builds on this idea. When requests share an eligible token prefix, the inference engine may reuse computation from an earlier request.

![Two prompt layouts: changing customer data first prevents reuse of later shared content; stable policies first allow a common prefix.](/images/blog/llm-prompt-caching/prefix-layout.svg)

*Place stable content first to make prefix reuse possible.*

This explains why two prompts containing similar information can have different caching behavior.

Caching does not mean storing and returning a previous answer. The model still generates a response for the current request.

## Build a Stable Prompt Architecture

Start by separating stable instructions from dynamic request data. Treat shared instructions as a versioned application component rather than rebuilding them differently on every request.

```python
def build_messages(policy, customer_context, question):
    return [
        {"role": "system", "content": policy},
        {
            "role": "user",
            "content": (
                f"Customer context:\n{customer_context}"
                f"\n\nQuestion:\n{question}"
            ),
        },
    ]
```

This example keeps the policy stable and places changing customer information later. It illustrates prompt construction rather than a complete provider-specific caching implementation.

In a real agent, the same principle applies to tool definitions. Avoid changing their order or descriptions without a reason. However, never expose additional tools or permissions just to improve cache reuse.

Cache behavior also depends on the serving infrastructure. [Preble](https://arxiv.org/abs/2407.00023) explores how request scheduling can balance prefix reuse against server load. Sending every similar request to one worker may improve cache locality but create a bottleneck.

The application and inference infrastructure therefore have different responsibilities. The application creates stable, meaningful inputs. The serving system decides how to reuse computation without overloading individual workers.

### Measure the actual savings

A high cache hit rate does not automatically mean lower total cost. Output tokens, cache writes, request volume, and model pricing also matter. Some providers, such as [OpenAI](https://platform.openai.com/pricing/), distinguish cached and uncached input prices.

Consider 1,000 requests with 8,000 shared tokens and 2,000 dynamic tokens each. Assume 80% of shared tokens are cache hits, with hypothetical prices of $2 per million uncached tokens and $0.20 per million cached tokens.

Without caching, input costs $20. With caching, 6.4 million cached tokens and 3.6 million uncached tokens cost $8.48, a 57.6% reduction in input cost. This example excludes output and cache-write charges and is not a benchmark or provider quote.

Before rolling out this design, replay a representative workload against both prompt structures. Keep the model, task inputs, and generation settings consistent.

Track cached input tokens, total cost per successful task, time to first token, and task completion rate. Include both cold-cache and warm-cache runs.

Also test whether changing the prompt order affects response quality. A cache-friendly prompt is not an improvement if it causes the agent to make worse decisions.

## Key Takeaways

Prompt caching is an architectural concern, not just a billing feature.

Keep stable instructions before changing request data where the model interface permits it. Measure cache reuse alongside task quality, latency, and total cost.

Most importantly, do not weaken security boundaries or remove necessary context to increase cache hits. The goal is to avoid repeated computation while preserving the agent's behavior.
