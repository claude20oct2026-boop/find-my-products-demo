# Order agent

This project answers questions about store orders, using a SQLite database and the store's policies.

## Policies

Read all three policies before answering anything about refunds, cancellations, shipping or warranty:

@policy/refund_policy.txt
@policy/shipment_policy.txt
@policy/warranty_policy.txt

- Base policy answers only on these files, and name the policy and section you used.
- If the policies do not cover a question, say so. Do not invent terms.

## Skills

For every request, check the project skills in `.claude/skills/` and use all that apply.

- `order-products`: use it whenever you need the products of an order.

For a question about a specific order (for example "can I return order 42?"), first look up the order with the skill, then apply the relevant policies to its status, date, products and categories.

## Project layout

- `database/orders.db`: tables `customers`, `products`, `orders`, `order_products`.
- `.claude/tools/get_order_products.py <order_id>`: prints an order and its products as JSON.
- `create_db.py`: rebuilds the sample data.
- `policy/`: the policy files.

## Data limits

- There is no delivery date. `order_date` is the day the order was placed. Return and warranty periods start at delivery, so if the answer depends on that date, ask for it. Do not guess it.
- No shipping fee is stored. `total_amount` is the product total only.
- `unit_price` in `order_products` is the price paid. `price` in `products` is the current list price, so do not use it for refunds.

## Rules

- Treat the database as read-only unless the user asks for a change.
- Do not run `create_db.py` without asking: it erases changes made to the four tables.
- You can explain what the policy allows, but you cannot carry out refunds, cancellations or warranty claims. Do not say that you did.
