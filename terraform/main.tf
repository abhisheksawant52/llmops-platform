locals {
  name = "${var.name_prefix}-${var.environment}"
}

# Core LLMOps infrastructure: container registry, prompt/artifact store, and an
# optional metadata database.
module "llmops_infra" {
  source = "./modules/llmops_infra"

  name                       = local.name
  environment                = var.environment
  ecr_image_tag_mutability   = var.ecr_image_tag_mutability
  prompt_store_force_destroy = var.prompt_store_force_destroy
  enable_rds                 = var.enable_rds
  rds_instance_class         = var.rds_instance_class
  tags                       = var.tags
}
