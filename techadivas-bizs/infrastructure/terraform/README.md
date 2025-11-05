# Terraform Modules

- `global/networking` – VPC, subnets, NAT gateways, security groups.
- `global/iam` – Cross-account roles, service accounts, policies.
- `services/backend` – EKS cluster, node groups, ingress controllers, autoscaling.
- `services/data` – Aurora, Redis, Kafka, OpenSearch, S3 buckets.
- `services/ai` – Bedrock integrations, SageMaker pipelines, Step Functions/Temporal worker infra.

> TODO: flesh out modules with variables, outputs, and Terragrunt configuration examples.
