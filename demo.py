import argparse
import csv
import os
from pathlib import Path
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description="Fetch a product and its S3 assets.")
    parser.add_argument("product_id")
    args = parser.parse_args()
    if not (bucket := os.getenv("ECO_BUCKET")):
        parser.error("Set ECO_BUCKET to your catalogue bucket name.")

    query = """
        SELECT product_id, name, price, image_key, description_key
        FROM products WHERE product_id = :'product_id';
    """
    result = subprocess.run(
        ["psql", "-X", "--csv", "-v", "ON_ERROR_STOP=1",
         "-v", f"product_id={args.product_id}"],
        input=query, text=True, stdout=subprocess.PIPE, check=True,
    )
    product = next(csv.DictReader(result.stdout.splitlines()), None)
    if product is None:
        parser.exit(2, f"No product found: {args.product_id}\n")

    print(f"RDS: {product['product_id']} | {product['name']} | {product['price']}",
          flush=True)
    downloads = Path("downloads")
    downloads.mkdir(exist_ok=True)

    with tempfile.TemporaryDirectory(dir=downloads) as staging:
        paths = []
        for field in ("image_key", "description_key"):
            key = product[field]
            destination = Path(staging) / field / Path(key).name
            destination.parent.mkdir()
            subprocess.run(
                ["aws", "s3", "cp", f"s3://{bucket}/{key}", str(destination),
                 "--only-show-errors"],
                check=True,
            )
            print(f"S3: {key} ({destination.stat().st_size} bytes)")
            paths.append(destination)

        print(f"Description: {paths[1].read_text(encoding='utf-8').strip()}")
        for path in paths:
            path.replace(downloads / path.name)


if __name__ == "__main__":
    main()
