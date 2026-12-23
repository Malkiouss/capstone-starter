resource "aws_s3_bucket" "models" {
  bucket = "capstone-models-tp08"
}
resource "aws_iam_policy" "read_models" {
  name = "tp08-read-models"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:GetObject"]
      Resource = "${aws_s3_bucket.models.arn}/models/*"
    }]
  })
}
