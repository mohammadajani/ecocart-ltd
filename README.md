# EcoCart Module 3 deployment guide

This package uses a Linux EC2 instance, Amazon RDS for PostgreSQL, and a private S3 bucket. The sample customer records are fictional. The six catalogue assets are bundled.

![EcoCart architecture](architecture.png)

## Deploy on AWS

1. In one region, launch a small Linux EC2 instance in an approved lab VPC. Connect using your lab's supported method. Install or verify Python 3.8+, PostgreSQL client tools (psql), AWS CLI, and sha256sum. Copy this folder to EC2.
2. Create a general-purpose S3 bucket with a unique name. Enable Block all public access, default SSE-S3 encryption, and versioning. Replace both REPLACE_WITH_BUCKET occurrences in s3-role-policy.json locally and attach the policy to an EC2 role assigned to the instance. The role must trust the EC2 service. Use the lab's equivalent role if it already supplies these permissions. Capture the bucket settings and role policy for evidence.
3. Create a small Single-AZ RDS PostgreSQL instance with initial database name ecocart. Use the same VPC as EC2 and the RDS wizard's EC2 connectivity option, or configure the DB security group to allow TCP 5432 from the EC2 security group. Keep the instance private. Verify encryption at rest and set automated backup retention, for example seven days. Record the selected engine version, region, class and retention. Capture the configuration once status is Available.
4. On EC2, enter this folder. Substitute your endpoint, bucket, region, and database username below. Get the AWS RDS CA bundle in the same folder. Enter the database password at the psql prompt. Use the lab's secret-handling mechanism if one is available.

```bash
export AWS_DEFAULT_REGION='replace-with-aws-region'
export ECO_BUCKET='replace-with-bucket-name'
export PGHOST='replace-with-rds-endpoint'
export PGPORT=5432
export PGDATABASE=ecocart
export PGUSER='replace-with-database-user'
export PGSSLMODE=verify-full
export PGSSLROOTCERT="$PWD/global-bundle.pem"

curl --fail --silent --show-error   https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem   -o "$PGSSLROOTCERT"

aws s3 cp assets/catalog/ "s3://$ECO_BUCKET/catalog/" --recursive
aws s3 ls "s3://$ECO_BUCKET/catalog/"
psql -f setup.sql
```

5. Capture the S3 upload log and object list and the psql results with row counts and catalogue keys. On a fresh database, the expected counts are 3 products and 3 customers. Running setup.sql again with the same files updates the same rows.
6. Run the demo and capture the actual results. Each matching hash pair must be identical. The final command is expected to exit with status 2 and print the missing product message.

```bash
python3 demo.py P101
sha256sum assets/catalog/P101.jpg downloads/P101.jpg
sha256sum assets/catalog/P101.txt downloads/P101.txt
python3 demo.py P102
python3 demo.py P999
```

7. In RDS, select the database and choose Actions → Take snapshot. Use a name such as ecocart-mod3-loaded. Wait until the snapshot is Available and capture the name, source instance, status and time. Retain the AWS snapshot for the required grading period. A console screenshot is evidence of the AWS resource.

## AWS references

- [Create and connect to RDS PostgreSQL](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_GettingStarted.CreatingConnecting.PostgreSQL.html)
- [Connect to PostgreSQL with the RDS CA bundle](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ConnectToPostgreSQLInstance.html)
- [Use the AWS CLI with S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/GettingStartedS3CLI.html)
- [Back up and restore an RDS instance](https://docs.aws.amazon.com/AmazonRDS/latest/gettingstartedguide/managing-backup-restore.html)

Check running resource and snapshot costs against your account's lab budget and retention requirements.
