from db import get_connection


def main():
    conn = None
    cur = None

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT 1")
        result = cur.fetchone()
        print(f"OK: подключение к MySQL работает, SELECT 1 -> {result[0]}")

        cur.execute("SELECT COUNT(*) FROM products")
        products_count = cur.fetchone()[0]
        print(f"OK: товаров в базе -> {products_count}")

        cur.execute("SELECT COUNT(*) FROM users")
        users_count = cur.fetchone()[0]
        print(f"OK: пользователей в базе -> {users_count}")

        cur.execute("SELECT COUNT(*) FROM orders")
        orders_count = cur.fetchone()[0]
        print(f"OK: заказов в базе -> {orders_count}")

    except Exception as ex:
        print("ERROR:", ex)

    finally:
        if cur:
            cur.close()

        if conn and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    main()