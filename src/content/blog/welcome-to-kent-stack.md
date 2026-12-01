---
title: "Welcome to the new Kent Stack"
description: "A short introduction to this engineering journal and how future AI articles will be reviewed."
pubDate: 2026-12-01
tags: ["Engineering", "AI"]
draft: false
---

This site is a new home for practical writing about AI engineering. The focus is not on hype. It is on what works, what fails, and how we can measure the difference.

Future articles will cover AI agent evaluation, architecture, test design, and maintainable software. Each article should explain the problem, show an actionable approach, and discuss trade-offs in plain English.

## A review-first publishing workflow

New articles will be prepared as Markdown and reviewed through GitHub pull requests. Only approved changes will be merged and deployed.

That keeps the content, code examples, diagrams, and version history together.

## What to expect

- Clear explanations without unnecessary jargon.
- Real-world examples and code where they help.
- Diagrams when they make a complex relationship easier to understand.
- Honest discussion of limitations and failure modes.

This is the beginning of that process.

## A small example

An agent test should record both the final result and the decisions made along the way:

```python
def evaluate_agent(trace, expected_result):
    assert trace.final_result == expected_result
    assert all(step.was_authorized for step in trace.tool_calls)
```

The review process is easier to explain with a small diagram:

<div class="mermaid">
flowchart LR
  A[Draft] --> B[Review]
  B --> C[Publish]
</div>
