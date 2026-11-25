resource "aws_ecr_repository" "app" {
  name                 = "${var.project_name}-${var.environment}"
  image_tag_mutability = "MUTABLE" # this means that you can overwrite existing image tags with new images

  #image_scanning_configuration {
  # scan_on_push = true #scan images for vulnerabilities when they are pushed to the repository
  #}

  tags = {
    Name        = "${var.project_name}-${var.environment}-ecr"
    Environment = var.environment
    Project     = var.project_name
  }
}
