import boto3 

#boto3 is how python talks with aws

BUCKET = "kusal-hospital-prices-raw"
s3 = boto3.client("s3", region_name="us-east-2")
s3.head_bucket(Bucket=BUCKET)
print("connected to", BUCKET)