from db import get_connection


class OrderService:
    @staticmethod
    def get_orders():
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT
                    o.order_id,
                    o.order_number,
                    o.article_text,
                    os.status_name,
                    pp.address_text,
                    o.order_date,
                    o.delivery_date
                FROM orders o
                JOIN order_statuses os ON os.status_id = o.status_id
                JOIN pickup_points pp ON pp.pickup_point_id = o.pickup_point_id
                ORDER BY o.order_number
                """
            )

            return cur.fetchall()

        finally:
            conn.close()

    @staticmethod
    def get_order_by_id(order_id: int):
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT
                    order_id,
                    order_number,
                    article_text,
                    order_date,
                    delivery_date,
                    pickup_point_id,
                    client_user_id,
                    pickup_code,
                    status_id
                FROM orders
                WHERE order_id = %s
                """,
                (order_id,),
            )

            return cur.fetchone()

        finally:
            conn.close()

    @staticmethod
    def get_order_statuses():
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT status_id, status_name
                FROM order_statuses
                ORDER BY status_name
                """
            )

            return cur.fetchall()

        finally:
            conn.close()

    @staticmethod
    def get_pickup_points():
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT pickup_point_id, address_text
                FROM pickup_points
                ORDER BY pickup_point_id
                """
            )

            return cur.fetchall()

        finally:
            conn.close()

    @staticmethod
    def get_next_order_number():
        conn = get_connection()

        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT COALESCE(MAX(order_number), 0) + 1
                FROM orders
                """
            )

            return cur.fetchone()[0]

        finally:
            conn.close()

    @staticmethod
    def get_next_pickup_code():
        conn = get_connection()

        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT COALESCE(MAX(pickup_code), 900) + 1
                FROM orders
                """
            )

            return cur.fetchone()[0]

        finally:
            conn.close()

    @staticmethod
    def parse_article_pairs(article_text: str):
        tokens = [
            token.strip()
            for token in str(article_text or "").split(",")
            if token.strip()
        ]

        if len(tokens) < 2 or len(tokens) % 2 != 0:
            raise ValueError("Артикулы задаются парами: артикул, количество.")

        pairs = []

        for index in range(0, len(tokens), 2):
            article = tokens[index]

            try:
                quantity = int(tokens[index + 1])
            except Exception:
                raise ValueError("Количество товара должно быть целым числом.")

            if quantity <= 0:
                raise ValueError("Количество товара должно быть больше нуля.")

            pairs.append((article, quantity))

        return pairs

    @staticmethod
    def save_order(model: dict):
        conn = get_connection()

        try:
            pairs = OrderService.parse_article_pairs(model["article_text"])
            cur = conn.cursor()

            article_ids = {}

            for article, _ in pairs:
                cur.execute(
                    """
                    SELECT product_id
                    FROM products
                    WHERE article = %s
                    """,
                    (article,),
                )

                row = cur.fetchone()

                if row is None:
                    raise ValueError(f"Товар с артикулом {article} не найден.")

                article_ids[article] = row[0]

            if model.get("order_id"):
                cur.execute(
                    """
                    UPDATE orders
                    SET
                        article_text = %s,
                        order_date = %s,
                        delivery_date = %s,
                        pickup_point_id = %s,
                        status_id = %s
                    WHERE order_id = %s
                    """,
                    (
                        model["article_text"],
                        model["order_date"],
                        model["delivery_date"],
                        model["pickup_point_id"],
                        model["status_id"],
                        model["order_id"],
                    ),
                )

                order_id = model["order_id"]

                cur.execute(
                    """
                    DELETE FROM order_items
                    WHERE order_id = %s
                    """,
                    (order_id,),
                )

            else:
                cur.execute(
                    """
                    INSERT INTO orders (
                        order_number,
                        article_text,
                        order_date,
                        delivery_date,
                        pickup_point_id,
                        client_user_id,
                        pickup_code,
                        status_id
                    )
                    VALUES (%s, %s, %s, %s, %s, NULL, %s, %s)
                    """,
                    (
                        model["order_number"],
                        model["article_text"],
                        model["order_date"],
                        model["delivery_date"],
                        model["pickup_point_id"],
                        model["pickup_code"],
                        model["status_id"],
                    ),
                )

                order_id = cur.lastrowid

            for article, quantity in pairs:
                cur.execute(
                    """
                    INSERT INTO order_items (
                        order_id,
                        product_id,
                        quantity
                    )
                    VALUES (%s, %s, %s)
                    """,
                    (
                        order_id,
                        article_ids[article],
                        quantity,
                    ),
                )

            conn.commit()

        finally:
            conn.close()

    @staticmethod
    def delete_order(order_id: int):
        conn = get_connection()

        try:
            cur = conn.cursor()
            cur.execute(
                """
                DELETE FROM orders
                WHERE order_id = %s
                """,
                (order_id,),
            )

            conn.commit()

        finally:
            conn.close()