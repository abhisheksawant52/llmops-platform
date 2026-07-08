variable "aws_region" {
  description = "AWS region for all resources."
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Deployment environment name (e.g. dev, prod)."
  type        = string
}

variable "name_prefix" {
  description = "Prefix applied to resource names."
  type        = string
  default     = "llmops"
}

variable "ecr_image_tag_mutability" {
  description = "Whether ECR image tags may be overwritten."
  type        = string
  default     = "IMMUTABLE"
}

variable "prompt_store_force_destroy" {
  description = "Allow deletion of the prompt-store bucket even if non-empty."
  type        = bool
  default     = false
}

variable "enable_rds" {
  description = "Whether to provision the optional metadata RDS instance."
  type        = bool
  default     = false
}

variable "rds_instance_class" {
  description = "Instance class for the optional metadata database."
  type        = string
  default     = "db.t3.micro"
}

variable "tags" {
  description = "Additional tags applied to all resources."
  type        = map(string)
  default     = {}
}
