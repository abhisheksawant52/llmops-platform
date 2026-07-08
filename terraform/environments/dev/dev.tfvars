aws_region  = "us-east-1"
environment = "dev"
name_prefix = "llmops"

ecr_image_tag_mutability   = "MUTABLE"
prompt_store_force_destroy = true

enable_rds = false

tags = {
  Owner = "platform-team"
  Tier  = "non-production"
}
