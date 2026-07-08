aws_region  = "us-east-1"
environment = "prod"
name_prefix = "llmops"

ecr_image_tag_mutability   = "IMMUTABLE"
prompt_store_force_destroy = false

enable_rds         = true
rds_instance_class = "db.t3.medium"

tags = {
  Owner = "platform-team"
  Tier  = "production"
}
