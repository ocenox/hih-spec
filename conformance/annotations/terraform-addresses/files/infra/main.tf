# @hih intent: The application’s log storage.
resource "aws_s3_bucket" "logs" {
  bucket = "app-logs"
}

# @hih boundary: No public IPs
module "vpc" {
  source = "./vpc"
}

// @hih intent: Target region.
variable "region" {
  type = string
}

locals {
  # @hih intent: All resources’ prefix.
  prefix = "app"
}

/* @hih intent: The application’s address. */
output "url" {
  value = "https://example.invalid"
}
