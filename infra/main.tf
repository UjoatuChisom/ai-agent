provider "aws" {
  region = "us-east-1"
}

resource "aws_s3_bucket" "memory" {
  bucket = "ai-agent-memory-${terraform.workspace}"
}

resource "aws_lambda_function" "agent" {
  function_name = "ai-agent-${terraform.workspace}"
  handler       = "handler.main"
  runtime       = "python3.11"
  role          = aws_iam_role.lambda_exec.arn
  filename      = "lambda.zip"
}