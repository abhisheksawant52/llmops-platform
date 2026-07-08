provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "llmops-platform"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}
