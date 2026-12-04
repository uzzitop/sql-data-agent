# Olist data dictionary

Context file for the agent. It explains what each table and column **means for the business**, so the agent can write correct SQL. The table structure itself is read from the database; this file adds what the structure cannot say.

**Dataset:** Olist, a Brazilian marketplace that connects small sellers with big online stores. Real, anonymized orders from **4 Sep 2016 to 17 Oct 2018** (99,441 orders). Money is in **Brazilian reais (BRL)**. Text such as cities and categories is in **Portuguese**.

## How the tables connect

```
customers ──< orders ──< order_items >── products ── product_category_name_translation
                 │             └──────>── sellers
                 ├──< order_payments
                 └──< order_reviews
geolocation: linked only by zip code prefix (no foreign key)
```

`──<` means "one to many": one customer row has many orders, one order has many items.

---

## customers

One row = **one customer inside one order**. Olist creates a new `customer_id` for every order.

| Column | Meaning |
|---|---|
| `customer_id` | Key of this table. Links to `orders.customer_id`. Changes on every order. |
| `customer_unique_id` | The real person. The same person keeps this id across orders. |
| `customer_zip_code_prefix` | First 5 digits of the zip code. |
| `customer_city` | City, lowercase Portuguese (e.g. `sao paulo`). |
| `customer_state` | Brazilian state, 2 letters (e.g. `SP`, `RJ`). |

⚠️ To count **people**, use `COUNT(DISTINCT customer_unique_id)`, never `customer_id`. There are 99,441 `customer_id` values but only 96,096 real people.

## orders

One row = **one order**. The center of the model.

| Column | Meaning |
|---|---|
| `order_id` | Key of the order. |
| `customer_id` | Who bought. Links to `customers`. |
| `order_status` | `delivered` (96,478), `shipped` (1,107), `canceled` (625), `unavailable` (609), `invoiced` (314), `processing` (301), `created` (5), `approved` (2). About 97% are delivered. |
| `order_purchase_timestamp` | When the customer bought. **Use this date for "sales by month/year".** |
| `order_approved_at` | When the payment was approved. |
| `order_delivered_carrier_date` | When the seller handed the package to the carrier. |
| `order_delivered_customer_date` | When the customer received it. Empty if not delivered. |
| `order_estimated_delivery_date` | Delivery date promised to the customer. |

## order_items

One row = **one unit of a product inside an order**. An order with 3 units has 3 rows.

| Column | Meaning |
|---|---|
| `order_id` | The order. |
| `order_item_id` | Position of the item inside the order: 1, 2, 3… Also the quantity: the highest number = units in the order. |
| `product_id` | What was sold. Links to `products`. |
| `seller_id` | Who sold it. Links to `sellers`. One order can have several sellers. |
| `shipping_limit_date` | Deadline for the seller to hand the item to the carrier. |
| `price` | Price of this unit, in BRL, **without shipping**. |
| `freight_value` | Shipping cost charged for this item, in BRL. |

## order_payments

One row = **one payment method used in an order**. An order can be paid with more than one method.

| Column | Meaning |
|---|---|
| `order_id` | The order. |
| `payment_sequential` | 1 for the first method, 2 for the second… |
| `payment_type` | `credit_card` (76,795), `boleto` (19,784; Brazilian bank slip, paid in cash or online), `voucher` (5,775), `debit_card` (1,529), `not_defined` (3). |
| `payment_installments` | Number of monthly installments ("meses") chosen. 1 = single payment. |
| `payment_value` | Amount paid with this method, in BRL (includes shipping). |

## order_reviews

One row = **one review of an order**, sent by the customer after delivery.

| Column | Meaning |
|---|---|
| `review_id` | Review id. The same review can cover more than one order (789 reviews do). |
| `order_id` | The reviewed order. |
| `review_score` | 1 (very bad) to 5 (very good). |
| `review_comment_title` | Optional title, Portuguese. Often empty. |
| `review_comment_message` | Optional comment, Portuguese. Often empty. |
| `review_creation_date` | When the review survey was sent to the customer. |
| `review_answer_timestamp` | When the customer answered it. |

## products

One row = **one product**.

| Column | Meaning |
|---|---|
| `product_id` | Key of the product. |
| `product_category_name` | Category in Portuguese (e.g. `beleza_saude`). Some products have no category. |
| `product_name_lenght` | Number of characters in the product name. ("lenght" is a typo in the original data; keep it.) |
| `product_description_lenght` | Number of characters in the description. |
| `product_photos_qty` | Number of photos published. |
| `product_weight_g` | Weight in grams. |
| `product_length_cm`, `product_height_cm`, `product_width_cm` | Package size in cm. |

## product_category_name_translation

One row = **one category** with its English name.

| Column | Meaning |
|---|---|
| `product_category_name` | Category in Portuguese. Links to `products`. |
| `product_category_name_english` | Category in English (e.g. `health_beauty`). |

⚠️ Two categories have no translation: `pc_gamer` and `portateis_cozinha_e_preparadores_de_alimentos`. Use a `LEFT JOIN` and show the Portuguese name when the English one is missing.

## sellers

One row = **one seller** (a small business selling on Olist).

| Column | Meaning |
|---|---|
| `seller_id` | Key of the seller. |
| `seller_zip_code_prefix` | First 5 digits of the zip code. |
| `seller_city` | City, lowercase Portuguese. |
| `seller_state` | State, 2 letters. |

## geolocation

One row = **one coordinate seen for a zip code prefix**. The same prefix appears many times with slightly different points.

| Column | Meaning |
|---|---|
| `geolocation_zip_code_prefix` | First 5 digits of the zip code. |
| `geolocation_lat`, `geolocation_lng` | Latitude and longitude. |
| `geolocation_city` | City. Spelling is not always consistent. |
| `geolocation_state` | State, 2 letters. |

⚠️ Not unique per zip code: 1,000,163 rows for only 19,015 prefixes. Before joining, reduce it to one row per prefix (for example the average lat/lng), or the join will multiply rows.

---

## Business terms

| Term | Definition | SQL idea |
|---|---|---|
| **Delivered order** | An order the customer received. | `order_status = 'delivered'` |
| **Sales / revenue** | Money from products sold, without shipping, unless the question says otherwise. | `SUM(order_items.price)` |
| **Total paid** | What customers paid, including shipping. | `SUM(order_payments.payment_value)` |
| **Average ticket** | Average money per order. | revenue ÷ `COUNT(DISTINCT order_id)` |
| **Unique customer** | A real person, not one order. | `COUNT(DISTINCT customer_unique_id)` |
| **Late delivery** | Received after the promised date. | `order_delivered_customer_date > order_estimated_delivery_date` |
| **Delivery time** | Days from purchase to receipt. | `order_delivered_customer_date - order_purchase_timestamp` |
| **Satisfaction** | Average review score, 1 to 5. | `AVG(review_score)` |

## Rules for the agent

1. Sales questions count **delivered orders** only, unless the user asks for all orders. Say which one you used.
2. Never add `price` from `order_items` and `payment_value` from `order_payments` in the same query: one order has several items and several payments, so the join multiplies the money.
3. Dates go by `order_purchase_timestamp`. The data ends in Oct 2018; the last months are incomplete, so warn before comparing them.
4. Show categories in English when a translation exists.
5. Money is in BRL. Do not convert to another currency.
