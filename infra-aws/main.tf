resource "aws_s3_bucket" "models" {
  bucket = "capstone-models-tp08"
}

# Aucun objet ne peut devenir public, même par erreur de politique.
resource "aws_s3_bucket_public_access_block" "models" {
  bucket                  = aws_s3_bucket.models.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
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
