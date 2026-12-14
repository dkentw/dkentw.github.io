---
title: "AI Agent Admission Control: Protect Capacity Before Execution"
description: "Learn how bounded queues, tenant limits, and workload budgets help production AI agents handle traffic spikes without wasting capacity or missing deadlines."
pubDate: 2026-12-14
tags: ["AI Agents", "Production Engineering", "Reliability", "Scalability"]
draft: false
cover: "/images/blog/agent-admission-control/cover.svg"
---

## The Problem: Too Many Agents, Too Little Capacity

Imagine a support platform that uses an AI agent to investigate customer tickets. Each task may require several model calls, a database search, and a request to an external service.

On a normal day, the platform handles the workload without trouble. During a product outage, hundreds of customers submit tickets at the same time. The agent service accepts every task, even though its model provider has limited capacity.

Requests begin to wait. Some expire before the agent finishes, while others continue consuming resources after the caller has stopped waiting.

Adding workers may make the problem worse if the model provider is already at its limit. The service needs a way to decide which work it can afford to start.

## Why Request Counts Are Not Enough

A traditional API request often has a fairly predictable cost. An agent task can be much harder to estimate because its execution path depends on intermediate results.

One ticket might need a single model call. Another might require ten calls and several slow tools. Limiting the number of incoming tickets alone does not account for this difference.

Google's [SRE chapter on handling overload](https://sre.google/sre-book/handling-overload/) explains why request counts can be a poor measure of resource use. Different requests can place very different demands on a service.

Amazon's [engineering report on load shedding](https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/) also describes how overload can reduce useful throughput. Work that finishes after a client deadline may consume capacity without delivering value.

For an agent service, this suggests a design principle: protect the resources needed to finish useful tasks, not just the endpoint that accepts them.

## Put Admission Control Before the Agent Loop

Admission control is a decision about whether the system should accept new work. It belongs in application code, before the agent starts making expensive calls.

For the support platform, define a maximum number of active tasks and a bounded waiting queue. Apply separate limits to model calls and slow tools, because these resources may have different capacity constraints.

A task should also have a deadline and a maximum execution budget. The budget can include model calls, input and output tokens, and tool calls. Check the remaining budget before starting each step, and use provider-reported usage to improve future estimates.

Consider an illustrative configuration with 20 active tasks, 40 waiting tasks, and a 60-second task deadline. These numbers are starting assumptions, not recommended production defaults.

When all active slots are occupied, the service can queue a new ticket only if there is room and enough time remains. Otherwise, it should reject the request or offer an explicitly asynchronous workflow with a separate capacity limit.

Use per-tenant limits so that one large customer cannot consume every slot. A shared limiter is necessary when multiple workers use the same provider quota. Reserve capacity atomically and release it when work ends; use expiring reservations or reconciliation to recover from worker failures.

For a caller that exceeds its rate limit, HTTP 429 is an appropriate response. [RFC 6585, Section 4](https://www.rfc-editor.org/rfc/rfc6585#section-4) defines this status and allows a Retry-After header. For general service overload, HTTP 503 may be more appropriate. Clients should not immediately retry rejected requests in a tight loop.

The service should also stop launching new steps when a task expires. Cancellation of a local request does not guarantee that a remote operation has stopped. For tools with side effects, use the safeguards described in [AI Agent Retries: How to Prevent Duplicate Actions](/blog/ai-agent-retries-idempotency/).

Test the design by replaying a mix of short and long tickets at increasing arrival rates. Include a slow model provider and a burst from one tenant. Measure completed tasks within their deadline, queue age, rejected requests, token usage, and per-tenant completion rates.

Compare these results against the same service without admission control. Count all offered tasks, including rejected ones, so that a lower latency for accepted work does not hide poor overall availability.

## Key Takeaways

An agent service should not accept unlimited work simply because its workers are available. Model quotas, tool capacity, and task deadlines are separate constraints.

Start with bounded queues, shared resource limits, and explicit task budgets. Tune them using load tests that measure useful completions rather than raw request throughput.

Admission control trades some immediate rejections for a better chance of finishing accepted work on time. Make that trade visible in your production metrics.
