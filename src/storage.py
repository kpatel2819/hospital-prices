from pathlib import Path
import boto3
import yaml

BUCKET = "kusal-hospital-prices-raw"
REGION = "us-east-2"
def s3_key(hospital):
    file = Path(hospital["file"])
    return f"raw/hospital={file.stem}/date={hospital['file_date']}/{file.name}"

def upload_all(config_path):
    with open(config_path) as f:
        hospitals = yaml.safe_load(f)
    s3 = boto3.client("s3", region_name=REGION)
    for h in hospitals:
        key = s3_key(h)
        print("Uploading", h["file"], "to", key)
        s3.upload_file(h["file"], BUCKET, key)
    print("Done")
    
def download_if_missing(hospital):
    path = Path(hospital["file"])
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading", path, "from S3")
        s3 = boto3.client("s3", region_name=REGION)
        s3.download_file(BUCKET, s3_key(hospital), str(path))
    return path

if __name__ == "__main__":
    upload_all("config/hospitals.yml")