---
title: "AI Agent Architecture: Keep Workflow State Outside the Chat"
description: "Learn how to separate conversation history from durable workflow state so AI agents can recover from crashes, track approvals, and resume work safely."
pubDate: 2026-12-11
tags: ["AI Agents", "Architecture", "Reliability", "Workflow"]
draft: false
cover: "/images/blog/agent-workflow-state/cover.svg"
---

A customer support agent checks an order, asks a manager to approve a refund, and waits. Hours later, the manager approves it. By then, the agent process has restarted and its conversation has been summarized.

The summary says the refund was discussed. But was it approved? Was the payment provider called? The agent needs facts, not another guess.

## The Problem: Chat History Is Not a Workflow

A conversation is useful for understanding what a user wants. It is a poor authority for deciding which business operations have actually happened.

Imagine that the support agent receives approval for a $50 refund. The model explains that it will issue the refund, but the process stops before calling the payment service. When the agent returns, the earlier message may sound like a completed action.

Keeping the full conversation does not solve this problem. A model can still confuse a plan with a result. Summarizing the conversation can make the distinction even harder to recover.

For operations that change real systems, the application should track progress independently of what the model says.

## Why Workflow State Needs Its Own Boundary

Conversation history answers questions about intent and context. Workflow state answers questions about progress, allowed transitions, and recorded outcomes.

This separation is not new. [AWS Step Functions](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-statemachines.html) passes structured data between states and exposes execution results. Its [workflow state documentation](https://docs.aws.amazon.com/step-functions/latest/dg/workflow-states.html) describes explicit transitions and different types of steps.

[Temporal's event history](https://docs.temporal.io/encyclopedia/event-history) takes a different approach. It records workflow events so that execution can recover through replay after a worker failure. The runtime can reuse recorded activity results instead of asking a model to reconstruct progress from a transcript.

These systems do not prove that every agent needs a workflow engine. They show that execution state can have its own representation and recovery rules.

The architectural trade-off is extra storage and coordination in exchange for more predictable recovery. A short, read-only chat may not need this complexity. A refund that waits for approval across several process lifetimes often does.

## Build a Durable State Boundary

For the refund agent, start with a small record that lives outside the conversation. A relational database is enough for many simple workflows.

![The conversation provides context while the workflow record stores verified progress and controls transitions.](/images/blog/agent-workflow-state/cover.svg)

*Keep conversational context separate from recorded business progress.*

The following is an illustrative record after approval, but before the refund has been confirmed.

```json
{
  "workflow_id": "refund-123",
  "order_id": "order-42",
  "amount_cents": 5000,
  "currency": "USD",
  "status": "approved",
  "approval_id": "approval-17",
  "payment_reference": null,
  "version": 3
}
```

The application should accept approval only from an authorized source and bind it to the exact order, amount, and currency. If those values change, the previous approval should no longer authorize the operation.

The model can propose the next action, but application code checks whether that action is valid. Before contacting the payment service, the application records a pending operation and a stable operation identifier.

If the payment request times out, the pending state remains. The application must reconcile the outcome with the payment provider or retry using a supported idempotency mechanism. A local database update alone cannot guarantee that an external payment happened exactly once.

When the provider confirms the refund, the application stores the payment reference and marks the workflow complete. Only then should the agent tell the customer that the refund succeeded.

Concurrent workers also need protection. A version check can reject stale updates to the workflow record, while a stable operation identifier helps prevent repeated external effects. These controls solve different problems.

To evaluate the design, stop the worker before the payment call, after the call but before recording its result, and while waiting for approval. Resume each workflow with a shortened conversation and compare its final state against the payment provider.

Measure incorrect completion reports, duplicate refunds, recovery success, and recovery time. The first two are safety failures, not merely quality issues. Use a test payment service rather than real customer funds.

## Key Takeaways

Keep conversation history for understanding the user. Keep workflow state for deciding what the application can safely do next.

Record approval and external outcomes as structured facts, and enforce valid transitions outside the model. Test recovery at the points where local state and external effects can disagree.

Start with the smallest durable mechanism that meets your recovery needs. Add a workflow engine when the number of steps, waiting periods, and failure cases makes manual coordination too difficult.
