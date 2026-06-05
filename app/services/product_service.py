from db import get_connection


class ProductService:
    @staticmethod
    def get_products():
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT
                    p.product_id,
                    p.article,
                    p.name,
                    c.name AS category_name,
                    p.description_text,
                    m.name AS manufacturer_name,
                    s.name AS supplier_name,
                    p.price,
                    p.unit_name,
                    p.stock_quantity,
                    p.discount_percent,
                    p.photo_file
                FROM products p
                JOIN categories c ON c.category_id = p.category_id
                JOIN manufacturers m ON m.manufacturer_id = p.manufacturer_id
                JOIN suppliers s ON s.supplier_id = p.supplier_id
                ORDER BY p.product_id
                """
            )

            return cur.fetchall()

        finally:
            conn.close()

    @staticmethod
    def get_product_by_id(product_id: int):
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT
                    p.product_id,
                    p.article,
                    p.name,
                    p.category_id,
                    p.description_text,
                    p.manufacturer_id,
                    p.supplier_id,
                    p.price,
                    p.unit_name,
                    p.stock_quantity,
                    p.discount_percent,
                    p.photo_file
                FROM products p
                WHERE p.product_id = %s
                """,
                (product_id,),
            )

            return cur.fetchone()

        finally:
            conn.close()

    @staticmethod
    def get_categories():
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT category_id, name
                FROM categories
                ORDER BY name
                """
            )

            return cur.fetchall()

        finally:
            conn.close()

    @staticmethod
    def get_manufacturers():
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT manufacturer_id, name
                FROM manufacturers
                ORDER BY name
                """
            )

            return cur.fetchall()

        finally:
            conn.close()

    @staticmethod
    def get_suppliers():
        conn = get_connection()

        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                """
                SELECT supplier_id, name
                FROM suppliers
                ORDER BY name
                """
            )

            return cur.fetchall()

        finally:
            conn.close()

    @staticmethod
    def save_product(model: dict):
        conn = get_connection()

        try:
            cur = conn.cursor()

            if model.get("product_id"):
                cur.execute(
                    """
                    UPDATE products
                    SET
                        article = %s,
                        name = %s,
                        category_id = %s,
                        description_text = %s,
                        manufacturer_id = %s,
                        supplier_id = %s,
                        price = %s,
                        unit_name = %s,
                        stock_quantity = %s,
                        discount_percent = %s,
                        photo_file = %s
                    WHERE product_id = %s
                    """,
                    (
                        model["article"],
                        model["name"],
                        model["category_id"],
                        model["description_text"],
                        model["manufacturer_id"],
                        model["supplier_id"],
                        model["price"],
                        model["unit_name"],
                        model["stock_quantity"],
                        model["discount_percent"],
                        model["photo_file"],
                        model["product_id"],
                    ),
                )

            else:
                cur.execute(
                    """
                    INSERT INTO products (
                        article,
                        name,
                        category_id,
                        description_text,
                        manufacturer_id,
                        supplier_id,
                        price,
                        unit_name,
                        stock_quantity,
                        discount_percent,
                        photo_file
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        model["article"],
                        model["name"],
                        model["category_id"],
                        model["description_text"],
                        model["manufacturer_id"],
                        model["supplier_id"],
                        model["price"],
                        model["unit_name"],
                        model["stock_quantity"],
                        model["discount_percent"],
                        model["photo_file"],
                    ),
                )

            conn.commit()

        finally:
            conn.close()

    @staticmethod
    def product_exists_in_orders(product_id: int):
        conn = get_connection()

        try:
            cur = conn.cursor()
            cur.execute(
                """
                SELECT COUNT(*)
                FROM order_items
                WHERE product_id = %s
                """,
                (product_id,),
            )

            return cur.fetchone()[0] > 0

        finally:
            conn.close()

    @staticmethod
    def delete_product(product_id: int):
        conn = get_connection()

        try:
            cur = conn.cursor()
            cur.execute(
                """
                DELETE FROM products
                WHERE product_id = %s
                """,
                (product_id,),
            )

            conn.commit()

        finally:
            conn.close()