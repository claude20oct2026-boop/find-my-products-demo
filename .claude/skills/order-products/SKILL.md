---
name: order-products
description: Look up all the products in an order by its order id, using the project's SQLite database. Use when the user asks what is in an order, which products or items an order contains, or for the details of a specific order number.
argument-hint: "[order_id]"
---

# Order products

Requested order id (may be empty): $ARGUMENTS

## Steps

1. Get the order id from the line above or from the user's message. If there is none, ask for it. Do not guess.
2. From the project root, run:

   ```bash
   python .claude/tools/get_order_products.py <order_id>
   ```

   For several orders, run it once per id.
3. Answer from the JSON output:
   - One line with the order id, customer name, order date and status.
   - A table of the products: name, category, quantity, unit price, line total.
   - The order total (`total_amount`).

## Errors

- `Order <id> not found.`: tell the user that no such order exists.
- `order id must be a positive integer`: ask the user for a valid id.
- `Database error`: report the message as it is. Do not run `create_db.py` to fix it unless the user agrees, because it erases changes made to the tables.
