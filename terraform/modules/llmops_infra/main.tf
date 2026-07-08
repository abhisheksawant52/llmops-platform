terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }
}

# Container registry for the service image.
resource "aws_ecr_repository" "service" {
  name                 = var.name
  image_tag_mutability = var.ecr_image_tag_mutability

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "AES256"
  }

  tags = var.tags
}

resource "aws_ecr_lifecycle_policy" "service" {
  repository = aws_ecr_repository.service.name

  policy = jsonencode({
    rules = [
      {
        rulePriority = 1
        description  = "Keep only the 20 most recent images"
        selection = {
          tagStatus   = "any"
          countType   = "imageCountMoreThan"
          countNumber = 20
        }
        action = {
          type = "expire"
        }
      }
    ]
  })
}

# S3 bucket for prompt versions and evaluation artifacts.
resource "aws_s3_bucket" "prompt_store" {
  bucket        = "${var.name}-prompt-store"
  force_destroy = var.prompt_store_force_destroy

  tags = var.tags
}

resource "aws_s3_bucket_versioning" "prompt_store" {
  bucket = aws_s3_bucket.prompt_store.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "prompt_store" {
  bucket = aws_s3_bucket.prompt_store.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "prompt_store" {
  bucket = aws_s3_bucket.prompt_store.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Optional metadata database for prompt/evaluation/deployment records.
resource "aws_db_instance" "metadata" {
  count = var.enable_rds ? 1 : 0

  identifier                  = "${var.name}-metadata"
  engine                      = "postgres"
  engine_version              = "16"
  instance_class              = var.rds_instance_class
  allocated_storage           = 20
  max_allocated_storage       = 100
  db_name                     = "llmops"
  username                    = "llmops"
  manage_master_user_password = true
  storage_encrypted           = true
  skip_final_snapshot         = true
  deletion_protection         = var.environment == "prod"

  tags = var.tags
}
