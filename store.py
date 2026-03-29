import datetime
import psycopg2
import os

def get_connection():
    return psycopg2.connect(
        host="dpg-d740j8tactks738728t0-a.oregon-postgres.render.com",
        port=5432,
        database="supercell",
        user="supercell_user",
        password="tTzQI2ATNoa1OdDtMTvmWvtHWEQ7A8pz"
    )

def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id SERIAL PRIMARY KEY,
            product_name TEXT,
            asin VARCHAR(20) UNIQUE,
            price NUMERIC(10, 2),
            brand_name TEXT,
            date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()



def create_tables_vishnu():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS brands (
                id         SERIAL PRIMARY KEY,
                name       TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id               SERIAL PRIMARY KEY,
                asin             TEXT NOT NULL,
                product_name     TEXT NOT NULL,
                brand_id         INTEGER REFERENCES brands(id),
                created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                main_search_term TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_prices (
                id          SERIAL PRIMARY KEY,
                product_id  INTEGER REFERENCES products(id) ON DELETE CASCADE,
                price       NUMERIC(10, 2) NOT NULL,
                recorded_at TIMESTAMP NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_competitors (
                id                    SERIAL PRIMARY KEY,
                product_id            INTEGER REFERENCES products(id) ON DELETE CASCADE,
                competitor_product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
                search_term           TEXT,
                created_at            TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS product_reviews (
                id          SERIAL PRIMARY KEY,
                product_id  INTEGER REFERENCES products(id) ON DELETE CASCADE,
                review_text TEXT,
                rating      NUMERIC(2, 1),
                review_date TEXT,
                created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        print("✅ All tables created successfully.")
    except Exception as e:
        conn.rollback()
        print(f"❌ Error creating tables: {e}")
    finally:
        cursor.close()
        conn.close()


# def insert_product(product_name: str, asin: str, price: str, brandName: str, date: str):
#     conn = get_connection()
#     cursor = conn.cursor()
#     try:
#         cursor.execute("""
#             INSERT INTO products (product_name, asin, price, brand_name, date)
#             VALUES (%s, %s, %s, %s, %s)
#         """, (product_name, asin, float(price[1:]) if price else None, brandName, date or None))
#         conn.commit()
#         print(f"✅ Product '{product_name}' inserted successfully.")
#     except Exception as e:
#         conn.rollback()
#         print(f"❌ Error inserting product: {e}")
#     finally:
#         cursor.close()
#         conn.close()


def insert_brand(name: str) -> None:
    """Insert a brand and return its generated ID."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO brands (name)
            VALUES (%s)
            RETURNING id
        """, (name,))
        brand_id = cursor.fetchone()[0]
        conn.commit()
        print(f"✅ Brand '{name}' inserted with ID {brand_id}.")
        return brand_id
    except Exception as e:
        conn.rollback()
        print(f"❌ Error inserting brand: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


def insert_product(
    asin: str,
    product_name: str,
    brand_id: int,
    main_search_term: str
) -> int:
    """Insert a product and return its generated ID."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO products (asin, product_name, brand_id, main_search_term)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """, (asin, product_name, brand_id, main_search_term))
        product_id = cursor.fetchone()[0]
        conn.commit()
        print(f"✅ Product '{product_name}' inserted with ID {product_id}.")
        return product_id
    except Exception as e:
        conn.rollback()
        print(f"❌ Error inserting product: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

def get_product_id(asin: str) -> int:
    """Look up a product by ASIN and return its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id FROM products WHERE asin = %s", (asin,))
        row = cursor.fetchone()
        return row[0] if row else None
    except Exception as e:
        print(f"❌ Error fetching product ID: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

def insert_product_price(
    product_id: int,
    price: float,
    recorded_at: datetime
)-> int:
    """Insert a price record for a product."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO product_prices (product_id, price, recorded_at)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (product_id, price, recorded_at or datetime.now()))
        price_id = cursor.fetchone()[0]
        conn.commit()
        print(f"✅ Price {price} for product ID {product_id} inserted.")
        return price_id
    except Exception as e:
        conn.rollback()
        print(f"❌ Error inserting product price: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


def insert_product_competitor(
    product_id: int,
    competitor_product_id: int,
    search_term: str
) -> int:
    """Insert a competitor relationship between two products."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO product_competitors (product_id, competitor_product_id, search_term)
            VALUES (%s, %s, %s)
            RETURNING id
        """, (product_id, competitor_product_id, search_term))
        competitor_id = cursor.fetchone()[0]
        conn.commit()
        print(f"✅ Competitor link (product {product_id} ↔ {competitor_product_id}) inserted.")
        return competitor_id
    except Exception as e:
        conn.rollback()
        print(f"❌ Error inserting competitor: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


def insert_product_review(
    product_id: int,
    review_text: str,
    rating: float,
    review_date: str
) ->int:
    """Insert a review for a product."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO product_reviews (product_id, review_text, rating, review_date)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """, (product_id, review_text, rating, review_date))
        review_id = cursor.fetchone()[0]
        conn.commit()
        print(f"✅ Review for product ID {product_id} inserted.")
        return review_id
    except Exception as e:
        conn.rollback()
        print(f"❌ Error inserting review: {e}")
        return None
    finally:
        cursor.close()
        conn.close()
        3