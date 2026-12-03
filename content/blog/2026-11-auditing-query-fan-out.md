---
title: Auditing Query Fan-Out from the Outside: What LLM APIs Hide About Web Search
date: 2026-11-20
lang: EN
read_time: 4 min read
tags: algorithmic-auditing, llm-search, transparency, portuguese
summary: When a web-search-enabled LLM answers a question, it quietly rewrites the user's prompt into derived queries. Here is what we learned auditing OpenAI, Anthropic, Google, and DeepSeek from the outside for US$22.61.
---

When you ask a modern language model a question with web search enabled, it rarely searches for what you actually wrote. Instead, the model decides whether to search at all, formulates its own **derived queries** (*query fan-out*), retrieves documents, selects a subset of sources, and returns a single cohesive synthesis.

Most of this intermediate pipeline is invisible to users—and often undocumented in public APIs.

## Auditing without provider agreements

In my doctoral research at PUC-SP (TIDD), we developed a seven-principle methodology to audit *query fan-out* strictly from the outside through providers' public, paid APIs. Rather than relying on proprietary access or scraping web UIs, we sent **960 paired API calls** to four commercial systems (OpenAI, Anthropic, Google, and DeepSeek) across 12 topics drawn from Google's Year in Search for Brazil, testing both **Brazilian Portuguese and English** prompts and simulated user origins in **Brazil and the United States**.

The entire application cost **US$22.61** at list price—well within reach of independent researchers, journalists, and civil society organizations.

## What we observed

- **Derived queries rarely match the prompt:** Across 2,015 derived queries, only 9% matched the user's literal prompt (and none in OpenAI's system).
- **Execution instability is high:** Only 13% of derived queries reappeared verbatim across identical repeated calls, and the decision to search at all flipped in 18 of 192 combinations.
- **Each provider relies on distinct source repertoires:** Google retrieved 11% of its sources from its own video platform, while 11% of DeepSeek's retrieved sources came from Chinese domains (nine in ten of them state media).
- **Prompt language shifts behavior far more than declared origin:** Prompting in Portuguese vs. English substantially reshaped both derived queries and `.br` source shares, while API observability varied widely—exposing between 3 and 9 of 13 process dimensions, with zero providers exposing how sources are selected.

> Transparency about AI-mediated search cannot rest on provider declarations alone. It must be independently verifiable from the outside.

## Why this matters outside English

Most algorithmic audits focus exclusively on English prompts and US/European contexts. Studying Brazilian Portuguese alongside English shows how language choice—and uneven API observability—directly acts as an information gatekeeper. As we prepare subsequent experimental waves and release our code and corpus openly, we hope this framework helps journalists, regulators, and researchers inspect generative search systems in practice.
