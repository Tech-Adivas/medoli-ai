## TechAdivas Bizs Platform

TechAdivas Bizs is a multi-app commerce ecosystem designed for micro-entrepreneur enablement across stationery and grocery verticals. The repository hosts independent mobile applications for wholesale, retail, and omnichannel experiences, alongside shared backend and infrastructure layers optimized for AI-driven operations.

### Repository Layout

- `backend/` – NestJS + TypeScript services providing GraphQL/REST APIs, AI orchestration, and shared domain logic.
- `mobile/` – Independent React Native (Expo) applications per business segment, sharing a design system via npm packages.
- `infrastructure/` – Terraform and deployment automation targeting Kubernetes on AWS with managed PostgreSQL, Redis, and vector search.
- `docs/` – Architecture, product strategy, and implementation guides.

### Tech Stack Summary

- **Mobile**: React Native (Expo), TypeScript, React Query, Zustand, Expo Router, Reanimated, Stripe SDK, and ML Kit integrations.
- **Backend**: NestJS, TypeScript, GraphQL + REST interfaces, Prisma ORM, PostgreSQL, Redis, Apache Kafka, Temporal.io for workflows, LangChain/LLM connectors for AI services.
- **Infrastructure**: Docker, Kubernetes (EKS), Terraform, GitHub Actions CI/CD, AWS Bedrock/OpenAI integration, S3 for assets, OpenSearch vector indexing.

### Getting Started

Each project contains its own README with setup instructions. Begin with `docs/architecture.md` for an end-to-end overview before bootstrapping individual apps or services.
