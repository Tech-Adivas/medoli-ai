# TechAdivas Bizs Architecture

## Overview

The TechAdivas Bizs platform unifies five mobile applications with a shared NestJS backend, modular infrastructure, and AI services tailored for instant delivery, wholesale orchestration, and shared-shelf enablement.

```
Mobile Apps (Expo RN) ─┐
                        ├─ API Gateway (NestJS GraphQL/REST)
Shared Shelf IoT Edge ─┘
                          │
                          ├─ Domain Services (Inventory, Orders, Sellers, AI, Payments)
                          │
                          ├─ Data Layer (PostgreSQL, Redis, Kafka, OpenSearch)
                          │
                          ├─ AI Layer (LangChain, Bedrock/OpenAI, Temporal workflows)
                          │
                          └─ Observability (OpenTelemetry, Grafana, Loki, Tempo)
```

## Mobile Layer

- Five Expo (React Native) apps: stationery wholesale/retail, grocery wholesale/retail, and omnichannel hub.
- Shared design tokens/components to be published as internal npm packages.
- Expo Router navigation + Zustand state + React Query data layer.
- Feature flags delivered via ConfigCat/LaunchDarkly wrapper for pilot rollouts.

## Backend Services

- **NestJS Monolith (Phase 1)** with modular architecture for future microservice extraction.
- GraphQL API for mobile personalization, REST endpoints for operational integrations.
- Domain modules: `inventory`, `orders`, `sellers`, `customers`, `ai-orchestration`, `payments`, `shared-shelf`.
- Pino logging, OpenTelemetry instrumentation, health probes.

### Data & Messaging

- PostgreSQL (Amazon Aurora) as system of record via Prisma ORM.
- Redis (ElastiCache) for caching, session tokens, real-time leaderboards.
- Apache Kafka (MSK) for event-driven flows: inventory sync, order lifecycle, AI events.
- OpenSearch for product search, vector embeddings, and analytics queries.

### AI & Automation

- LangChain orchestrations hitting AWS Bedrock/OpenAI for LLM-powered concierge, merchandising, and anomaly detection.
- Temporal.io (or AWS Step Functions) for long-running workflows: restock suggestions, reverse logistics, compliance checks.
- ML pipelines (SageMaker) for inventory forecasting and demand sensing.

## Infrastructure & Deployment

- Containerized workloads using Docker, deployed to AWS EKS via Terraform.
- GitHub Actions CI/CD: lint, test, build, security scans, preview deployments.
- Secrets managed with AWS Secrets Manager + SSM Parameter Store.
- CDN (CloudFront) for asset delivery, S3 for media (product imagery, marketing).
- Observability stack: Prometheus metrics, Grafana dashboards, Loki logs, Tempo traces.

## Security & Compliance

- Cognito/Auth0 for authentication (retail), federated SSO for wholesale enterprises.
- RBAC enforced via NestJS guards and attribute-based policies.
- Data encryption at rest (KMS) and in transit (TLS 1.2+).
- Compliance targets: FSSAI, GST, ISO 27001 readiness, e-waste handling norms.

## Integration Points

- POS/ERP connectors for partner stores (Tally, Zoho Books).
- Payment gateways: Razorpay, Stripe (international), UPI support.
- Logistics APIs: Dunzo, Shadowfax, custom fleet telemetry ingestion.
- IoT sensors at shared shelves for stock level monitoring.

## Scaling Roadmap

1. **MVP**: Single region deployment, monolith backend, initial AI concierge (LLM via API).
2. **Growth**: Introduce Kafka events, vector search, multi-region read replicas, AI fine-tuning.
3. **Scale**: Break out critical domains (orders, inventory) into microservices, add multi-tenant support, integrate robotics data.

## Open Questions

- Selection of feature flag provider vs. in-house solution.
- Decision between Temporal.io and Step Functions for workflow orchestration.
- Final auth strategy for B2B credit lines and KYC.
