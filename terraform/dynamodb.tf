variable "project_name" {
  description = "Name prefix for AWS resources"
  type        = string
  default     = "knowledge-hub"
}

resource "aws_dynamodb_table" "knowledge_hub" {
  name         = "${var.project_name}-data"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "PK"
  range_key    = "SK"

  attribute {
    name = "PK"
    type = "S"
  }

  attribute {
    name = "SK"
    type = "S"
  }

  tags = {
    Project = var.project_name
  }
}
