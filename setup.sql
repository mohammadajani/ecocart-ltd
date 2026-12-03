\set ON_ERROR_STOP on
BEGIN;

CREATE TABLE IF NOT EXISTS products (
    product_id text PRIMARY KEY,
    name text NOT NULL,
    price numeric(10,2) NOT NULL CHECK (price >= 0),
    image_key text NOT NULL,
    description_key text NOT NULL
);

CREATE TABLE IF NOT EXISTS customers (
    customer_id text PRIMARY KEY,
    name text NOT NULL,
    email text NOT NULL UNIQUE
);

CREATE TEMP TABLE product_import (LIKE products INCLUDING ALL) ON COMMIT DROP;
CREATE TEMP TABLE customer_import (LIKE customers INCLUDING ALL) ON COMMIT DROP;

\copy product_import (product_id, name, price, image_key, description_key) FROM 'products.csv' WITH (FORMAT csv, HEADER true)
\copy customer_import (customer_id, name, email) FROM 'customers.csv' WITH (FORMAT csv, HEADER true)

INSERT INTO products
SELECT * FROM product_import
ON CONFLICT (product_id) DO UPDATE SET
    name = EXCLUDED.name,
    price = EXCLUDED.price,
    image_key = EXCLUDED.image_key,
    description_key = EXCLUDED.description_key;

INSERT INTO customers
SELECT * FROM customer_import
ON CONFLICT (customer_id) DO UPDATE SET
    name = EXCLUDED.name,
    email = EXCLUDED.email;

COMMIT;

SELECT 'products' AS dataset, count(*) FROM products
UNION ALL
SELECT 'customers', count(*) FROM customers;

SELECT product_id, name, image_key, description_key FROM products ORDER BY product_id;
