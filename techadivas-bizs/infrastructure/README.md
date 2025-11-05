# Infrastructure Blueprint

## Platform Choices

- **Cloud**: AWS (EKS for containers, Aurora PostgreSQL, ElastiCache Redis, MSK Kafka, OpenSearch, Bedrock).
- **IaC**: Terraform with Terragrunt wrappers for environment-specific overrides.
- **CI/CD**: GitHub Actions deploying to staging/production via ArgoCD.
- **Secrets**: AWS Secrets Manager + Parameter Store; SOPS for local encryption.

## Directory Structure

- `terraform/`
  - `global/` – Shared resources (network, IAM, observability stack).
  - `environments/` – `dev`, `staging`, `prod` modules referencing global.
  - `services/` – Backend, AI workers, data pipelines.

## Deployment Pipeline

1. PR triggers lint/test for backend and mobile apps.
2. Terraform plan executes in GitHub Actions with manual approval gates.
3. Docker images pushed to ECR; ArgoCD syncs workloads to EKS clusters.
4. Expo EAS handles mobile builds; over-the-air updates managed per app.

## Observability & Ops

- OpenTelemetry collectors sidecar with backend pods.
- Prometheus Operator for metrics, Grafana dashboards preconfigured.
- Loki + Tempo for logs and traces.
- PagerDuty / Opsgenie integration for alerts.

## Security Posture

- Network segmentation via VPC with public/private subnets.
- WAF + CloudFront shielding customer endpoints.
- IAM roles for service accounts (IRSA) to enforce least privilege.
- Automated security scans (Snyk, Trivy) integrated in CI.

## To Do

- Add Terraform modules for networking, databases, and observability.
- Define cost monitoring dashboards (AWS Cost Explorer + custom KPIs).
- Document DR strategy (multi-AZ, backups, runbooks).
