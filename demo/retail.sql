CREATE TABLE customers (id INTEGER PRIMARY KEY, region TEXT NOT NULL);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    order_date TEXT NOT NULL,
    status TEXT NOT NULL,
    net_cents INTEGER NOT NULL
);
CREATE TABLE order_items (
    order_id INTEGER NOT NULL REFERENCES orders(id),
    sku TEXT NOT NULL,
    quantity INTEGER NOT NULL
);

INSERT INTO customers VALUES (1, 'South'), (2, 'North'), (3, 'South'), (4, 'West');
INSERT INTO orders VALUES
    (101, 1, '2026-01-04', 'completed', 12500),
    (102, 2, '2026-01-12', 'completed', 7400),
    (103, 2, '2026-01-16', 'cancelled', 3600),
    (104, 3, '2026-02-02', 'completed', 9100),
    (105, 1, '2026-02-04', 'completed', 10300),
    (106, 4, '2026-02-06', 'pending', 5800),
    (107, 2, '2026-02-11', 'completed', 6200);
INSERT INTO order_items VALUES
    (101, 'A', 2), (101, 'B', 1),
    (102, 'A', 1), (103, 'A', 1),
    (104, 'B', 3), (105, 'B', 1), (105, 'C', 2),
    (106, 'C', 1), (107, 'C', 2);
