# Modules Overview

This directory will host feature modules for the TechAdivas Bizs backend, including:

- `inventory` – Cross-vertical SKU catalog, availability feeds, planogram metadata.
- `orders` – Order orchestration, workflow dispatch, payment reconciliation.
- `sellers` – Onboarding, compliance verification, analytics for shared-shelf partners.
- `ai-orchestration` – LLM pipelines, recommendation services, forecasting jobs.
- `customers` – Profiles, preferences, loyalty signals.

Each module should expose domain-driven services and DTOs while sharing infrastructure primitives via `src/shared`.
