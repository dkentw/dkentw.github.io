---
title: "LLM Structured Outputs: Valid JSON Is Not Valid Data"
description: "Learn how to validate structured LLM outputs against source evidence, handle missing data, and prevent incorrect records from entering production systems."
pubDate: 2026-12-21
tags: ["LLM","Production AI","Data Validation","Architecture"]
draft: false
cover: "/images/blog/llm-structured-output-validation/cover.svg"
---

## The Problem: A Valid Record Can Still Be Wrong

Imagine an invoice processing service that uses an LLM to extract an invoice number, currency, and total. It also asks for the page and line that support each value. Every required field is present, and every value has the expected type. The service saves the record.

Later, an accountant finds that the model copied the subtotal instead of the final amount. The response passed validation because both amounts were valid integers. The service had checked the format without checking what the number meant.

For this service, a useful result is a record that someone can check against the invoice. A schema gives the model and the application a shared format. The service still needs a rule for deciding whether to accept the result.

## Why Schema Validation Is Only the First Step

[JSON Schema](https://json-schema.org/overview/what-is-jsonschema) describes the structure and constraints of JSON data. A schema can require a nonnegative integer for the amount and restrict currency to a known set. It cannot determine whether the invoice actually uses that currency or whether the extracted amount is the total due.

[OpenAI's Structured Outputs guide](https://developers.openai.com/api/docs/guides/structured-outputs) describes how supported models can follow a supplied schema. The application still needs to handle incomplete responses and refusals. A well-formed response can also contain a plausible value copied from the wrong part of a document.

Required fields introduce a trade-off. A field can be mandatory in the response while allowing a null value when the source is unreadable. That gives the model a way to report missing data and gives the application an explicit reason to hold the record for review.

## Build a Validation Boundary Before Storage

Give every page and extracted text line a stable identifier. Ask the model to return the total with the identifier of the line that supports it. Keep the original document and extracted text available to the application so it can evaluate the claim independently.

| Line | Source text |
| --- | --- |
| L12 | Subtotal: USD 100.00 |
| L13 | Tax: USD 8.00 |
| L14 | Total due: USD 108.00 |

A model might return 10000 cents with evidence L12. The evidence contains that amount, but the line supports the subtotal. A validator that only checks whether the amount appears in the document would accept the wrong record.

For a known template, application code can locate the total-due line and parse its value. Compare the model's amount, currency, and evidence identifier with the result. Use decimal arithmetic or correctly scaled minor units and account for currencies with different scales. This example uses USD only. Send unknown templates, inconsistent evidence, and unclear scans to review.

[Pydantic AI's output documentation](https://pydantic.dev/docs/ai/core-concepts/output/) describes output validation and retry behavior. Limit retries to issues the model can correct, such as a claim that references the wrong line when clear evidence is available. An unreadable scan still needs review. Record the document reference, extraction version, and rejection reason so developers can investigate false accepts.

Test the validator with fixtures before making inference calls. Include a correct total, a subtotal used as the total, conflicting currencies, and missing evidence identifiers. Then test the complete pipeline on labelled invoices, including poor scans. Report field accuracy, incorrect acceptance, and review workload together. A system that rejects every invoice has low incorrect acceptance and no practical value.

## Key Takeaways

Use a schema to define the model interface and application code to verify the extracted facts. Make missing evidence an explicit state and send uncertain records to review. Measure the acceptance and review rates as you change the rules.

For related testing ideas, see [Testing AI Agents: The Right Answer Is Only Half the Story](/blog/testing-ai-agents-right-answer-half-story/).
