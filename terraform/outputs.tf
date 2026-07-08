output "ecr_repository_url" {
  description = "URL of the ECR repository hosting the service image."
  value       = module.llmops_infra.ecr_repository_url
}

output "prompt_store_bucket" {
  description = "Name of the S3 bucket used for prompt and artifact storage."
  value       = module.llmops_infra.prompt_store_bucket
}

output "rds_endpoint" {
  description = "Endpoint of the optional metadata database (null when disabled)."
  value       = module.llmops_infra.rds_endpoint
}
