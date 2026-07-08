variable "name" {
  description = "Base name for resources in this module."
  type        = string
}

variable "environment" {
  description = "Deployment environment name."
  type        = string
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
