output "ecr_repository_url" {
  description = "URL of the ECR repository."
  value       = aws_ecr_repository.service.repository_url
}

output "prompt_store_bucket" {
  description = "Name of the prompt/artifact S3 bucket."
  value       = aws_s3_bucket.prompt_store.bucket
}

output "rds_endpoint" {
  description = "Endpoint of the optional metadata database (null when disabled)."
  value       = var.enable_rds ? aws_db_instance.metadata[0].endpoint : null
}
