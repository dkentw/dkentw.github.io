---
title: "AI-Generated Tests: Prove They Can Catch Real Defects"
description: "Learn how to validate AI-generated tests with independent assertions, controlled faults, and mutation testing without paying for repeated model calls."
pubDate: 2026-12-07
tags: ["AI Agents", "Testing", "Evaluation", "Python"]
draft: false
cover: "/images/blog/validating-ai-generated-tests/cover.svg"
---

## A passing test is not enough

Imagine a coding agent writes tests for a refund service. The service should reject refunds above the original payment amount. The agent produces a pytest suite, runs it, and reports that every test passes.

But one test replaces the refund validation function with a mock that always returns true. Another checks that a mocked payment gateway returns the value that the test itself supplied. Neither test proves that the real refund policy works.

This is a problem with the evidence, not just the generated code. A test can pass because the implementation is correct, or because the test never checks the behavior that matters.

When an AI agent writes tests, the acceptance process should check whether those tests can detect defects. A green test report alone cannot answer that question.

## Why coverage and mocks can mislead

Coverage tells us which code ran. It does not tell us whether the assertions would detect a wrong result. A test can execute a refund calculation without checking the amount.

Mocks are useful for controlling external services and reproducing rare failures. However, replacing the policy under test removes the very behavior we need to verify. The [pytest monkeypatch documentation](https://docs.pytest.org/en/latest/how-to/monkeypatch.html) explains how patches replace dependencies and recommends explicit dependencies where practical.

The distinction is important: replacing a payment gateway to avoid a real transaction is reasonable. Replacing the refund policy in a test of that policy is not.

Google's engineering guidance on [test fidelity](https://testing.googleblog.com/2024/02/increase-test-fidelity-by-avoiding-mocks.html) also explains why real implementations and well-maintained fakes can provide stronger evidence than mocks. Its guidance on [testing behavior](https://testing.googleblog.com/2013/08/testing-on-toilet-test-behavior-not.html) supports checking public contracts rather than internal implementation details.

These principles apply to human-written tests too. AI generation makes independent review especially important because the same model may misunderstand both the implementation and its expected behavior.

## Validate tests against controlled faults

Start with a trusted specification. For the refund service, define the maximum allowed amount, the expected rejection response, and the rule that rejected requests must not trigger a payment. Keep these expectations outside the agent's editable workspace.

Run the generated tests against a known-good baseline. If they fail, investigate before measuring their ability to detect faults. A passing baseline is necessary, but it is only the first step.

Next, introduce a small, controlled defect in an isolated copy of the implementation. For example, remove the maximum-amount check. Run the same tests without allowing the agent to change them. A useful test should now fail because an invalid refund was accepted or because an unwanted payment was recorded.

Try a second defect that rejects an exact full refund. This checks the other side of the boundary. Both faults should be detectable through the public service interface.

This approach is called mutation testing. Tools such as [Cosmic Ray](https://cosmic-ray.readthedocs.io/en/latest/how-tos/implementation.html) automate source changes and test execution. You do not need two separately maintained application builds: for suitable Python services, temporary source copies can be enough.

Keep the evaluation runner, fault definitions, and result collection outside the agent's write permissions. Use a disposable environment with no production credentials. A local fake gateway can record refund requests, allowing the tests to verify side effects without moving real money.

For a small evaluation, record three signals:

- Baseline pass rate: how often the unchanged implementation passes.
- Fault detection rate: detected faults divided by valid, non-equivalent faults.
- Evaluation cost: model tokens and test execution time, reported separately.

A fault that fails to load or crashes the test infrastructure is not evidence of a useful assertion. Equivalent mutations, which do not change observable behavior, should not count against the tests. Report exclusions separately.

Start with a few faults linked to important business rules. Run those checks on each generated suite, then use a broader mutation campaign periodically. Once the tests are generated, the evaluation can run without further model calls. This keeps token costs predictable, although test execution still consumes compute.

## Key takeaways

Do not accept generated tests just because they pass or increase coverage. Require evidence that they detect specific, meaningful defects.

Let the agent write tests, but keep the expected behavior and evaluation controls independent. Allow mocks at external boundaries, not as substitutes for the behavior being tested.

Mutation testing is not proof of complete correctness. It is a practical way to measure whether a test suite can catch the kinds of mistakes you care about, before trusting it in CI.
