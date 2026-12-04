---
title: "AI Agent Security: Authorize Tool Calls Outside the Model"
description: "Protect AI agents from indirect prompt injection by enforcing tool permissions outside the model, binding approvals to actions, and testing real side effects."
pubDate: 2026-12-04
tags: ["AI Agents", "Security", "Architecture", "MCP"]
draft: false
cover: "/images/blog/agent-tool-authorization/cover.svg"
---

## The problem: a document is not a permission

Imagine a support agent that reads customer tickets and drafts replies. It can look up an order, check its status, and send an email after approval.

A customer attaches a document containing instructions to send private order details to a different address. The model reads the document while trying to solve the ticket. It may treat those instructions as part of its task.

This is indirect prompt injection: instructions reach the model through data rather than a direct user request. Researchers have shown that retrieved content can change how LLM applications call external services [1].

The problem is not simply that the model might make a bad decision. The problem is that the system might give that decision the power to act.

## Why a valid tool call is not enough

A tool schema tells the model which arguments a function accepts. It can help reject missing fields or incorrect types. It does not tell the application whether the current user has permission to perform an action.

For example, an email request can contain a valid recipient, subject, and body while still sending information to an unauthorized person.

A stronger system prompt may reduce the chance of such a request. However, OWASP notes that techniques such as retrieval and fine-tuning do not fully solve prompt injection [2].

The distinction matters when an agent has access to real systems. A model can suggest an action, but the application must decide whether that action is allowed.

This also applies to MCP tools. The November 2025 MCP specification calls for server-side access controls and input validation. It also recommends client-side confirmation for sensitive operations [3].

These controls address different problems. Input validation checks the shape of a request. Authorization checks whether the request is allowed. Approval confirms that a person agrees to a specific action.

## Put the security boundary at the tool

![The model proposes a tool call. A policy gate checks trusted identity and task scope before allowing a read or requiring approval for a send.](/images/blog/agent-tool-authorization/tool-boundary.svg)

*Figure 1. The model proposes actions; application code and the tool service enforce permissions.*

Start with a narrow task scope. In our support example, the application knows which employee is signed in and which ticket they opened. It also knows which customer owns the order.

Keep that context outside the model. Do not let a tool argument replace the employee identity, ticket scope, or customer account. The tool service should check access using trusted application context and current account permissions.

Next, separate reading from sending. A read operation can return the minimum order details needed for the ticket. A send operation should require approval of the exact recipient and message.

Store the approved action on the server. Bind it to the employee, ticket, recipient, message, and an expiration time. If the model changes any of those values, require a new approval.

Before sending, check the current permissions again. Consume the approval once and use an idempotency key with a send service that supports it. This reduces duplicate sends if a network request fails. See [AI agent retries and idempotency](/blog/ai-agent-retries-idempotency/) for the related failure-handling problem.

This design also needs narrow service credentials. A tool that only reads order status should not have permission to export all customer records. MCP security guidance discusses scope minimization and warns against passing tokens to services for which they were not issued [4].

There is a cost. More checks add implementation work, and approval adds friction. Use automatic execution for low-risk operations within a clear scope. Reserve human approval for actions that expose data or change external state.

Test the boundary independently of the model. Use a fake mail service and submit requests directly to the tool layer. Include an allowed read, an order outside the ticket scope, an unapproved send, a changed recipient after approval, and an expired approval.

Then run the same cases through the full agent, including tickets with misleading document content. Track unauthorized side effects, allowed-task completion, and approval frequency. A blocked request is not a successful attack, even if the model proposed it.

Set a release gate of zero unauthorized side effects in the defined test suite. This is a proposed engineering target, not proof that the system is secure. Review logs for blocked actions without storing unnecessary customer data.

## Key takeaways

Treat retrieved content as data, not authority. Keep identity, task scope, and permissions in trusted application code.

Let the model propose actions. Enforce access at the tool service, and bind sensitive approvals to the exact operation.

Measure security at the point where actions affect real systems. A better prompt is useful, but it should not be your only security boundary.

**Sources**

[1] [Greshake et al., Indirect Prompt Injection (2023)](https://arxiv.org/abs/2302.12173)

[2] [OWASP LLM01:2025 — Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)

[3] [MCP Tools specification, 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)

[4] [MCP Security Best Practices, 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/security_best_practices)

Sources checked on 4 December 2026.
