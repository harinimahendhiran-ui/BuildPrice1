

import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "buildprice.db"

MATERIAL_CATALOGUE = [
    ("OPC 53 Grade Cement", "Cement & Construction Chemicals", "50 kg bag"),
    ("OPC 43 Grade Cement", "Cement & Construction Chemicals", "50 kg bag"),
    ("PPC Cement", "Cement & Construction Chemicals", "50 kg bag"),
    ("White Cement", "Cement & Construction Chemicals", "25 kg bag"),
    ("Tile Adhesive", "Cement & Construction Chemicals", "20 kg bag"),
    ("Wall Putty", "Cement & Construction Chemicals", "20 kg bag"),
    ("TMT Steel 8 mm", "Steel & Reinforcement", "kg"),
    ("TMT Steel 10 mm", "Steel & Reinforcement", "kg"),
    ("TMT Steel 12 mm", "Steel & Reinforcement", "kg"),
    ("TMT Steel 16 mm", "Steel & Reinforcement", "kg"),
    ("Binding Wire", "Steel & Reinforcement", "kg"),
    ("M-Sand", "Sand & Aggregates", "CFT"),
    ("P-Sand", "Sand & Aggregates", "CFT"),
    ("River Sand", "Sand & Aggregates", "CFT"),
    ("20 mm Blue Metal", "Sand & Aggregates", "CFT"),
    ("40 mm Blue Metal", "Sand & Aggregates", "CFT"),
    ("Gravel", "Sand & Aggregates", "CFT"),
    ("Quarry Dust", "Sand & Aggregates", "CFT"),
    ("Red Clay Brick", "Bricks & Blocks", "piece"),
    ("Fly Ash Brick", "Bricks & Blocks", "piece"),
    ("AAC Block", "Bricks & Blocks", "piece"),
    ("Solid Concrete Block", "Bricks & Blocks", "piece"),
    ("Hollow Concrete Block", "Bricks & Blocks", "piece"),
    ("Ready Mix Concrete M20", "Ready-Mix Concrete & Precast", "m3"),
    ("Ready Mix Concrete M25", "Ready-Mix Concrete & Precast", "m3"),
    ("Ceramic Floor Tile", "Flooring & Tiles", "sq.ft"),
    ("Vitrified Floor Tile", "Flooring & Tiles", "sq.ft"),
    ("Wall Tile", "Flooring & Tiles", "sq.ft"),
    ("Granite Slab", "Flooring & Tiles", "sq.ft"),
    ("Marble Slab", "Flooring & Tiles", "sq.ft"),
    ("PVC Water Pipe", "Plumbing Materials", "running ft"),
    ("CPVC Pipe", "Plumbing Materials", "3 m length"),
    ("UPVC Pipe", "Plumbing Materials", "3 m length"),
    ("PVC Pipe Fittings", "Plumbing Materials", "piece"),
    ("Water Tap", "Plumbing Materials", "piece"),
    ("Water Closet", "Plumbing Materials", "piece"),
    ("Wash Basin", "Plumbing Materials", "piece"),
    ("Overhead Water Tank", "Plumbing Materials", "unit"),
    ("Electrical Wire 1.5 sq.mm", "Electrical Materials", "90 m coil"),
    ("Electrical Wire 2.5 sq.mm", "Electrical Materials", "90 m coil"),
    ("Electrical Wire 4 sq.mm", "Electrical Materials", "90 m coil"),
    ("Modular Switch", "Electrical Materials", "piece"),
    ("Power Socket", "Electrical Materials", "piece"),
    ("MCB", "Electrical Materials", "piece"),
    ("Distribution Board", "Electrical Materials", "unit"),
    ("LED Light", "Electrical Materials", "piece"),
    ("Ceiling Fan", "Electrical Materials", "piece"),
    ("Flush Door", "Doors, Windows & Wood", "piece"),
    ("Teak Wood Door", "Doors, Windows & Wood", "piece"),
    ("UPVC Window", "Doors, Windows & Wood", "sq.ft"),
    ("Aluminium Window", "Doors, Windows & Wood", "sq.ft"),
    ("Plywood Sheet", "Doors, Windows & Wood", "sheet"),
    ("Interior Emulsion Paint", "Painting Materials", "litre"),
    ("Exterior Emulsion Paint", "Painting Materials", "litre"),
    ("Wall Primer", "Painting Materials", "litre"),
    ("Enamel Paint", "Painting Materials", "litre"),
    ("Wood Polish", "Painting Materials", "litre"),
    ("Waterproofing Chemical", "Waterproofing & Roofing", "litre"),
    ("Roofing Sheet", "Waterproofing & Roofing", "sq.ft"),
    ("Roof Tile", "Waterproofing & Roofing", "piece"),
    ("Nails", "Other", "kg"),
    ("Screws", "Other", "piece"),
]


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _columns(cursor, table):
    return {
        row["name"]
        for row in cursor.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()
    }


def _ensure_column(cursor, table, definition):
    column = definition.split()[0]
    if column not in _columns(cursor, table):
        cursor.execute(
            f"ALTER TABLE {table} ADD COLUMN {definition}"
        )


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                category TEXT,
                price REAL,
                unit TEXT,
                city TEXT,
                supplier TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                price_type TEXT DEFAULT 'Price unavailable',
                source TEXT DEFAULT '',
                source_url TEXT DEFAULT ''
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                material_id INTEGER,
                price REAL,
                city TEXT,
                recorded_at TEXT DEFAULT CURRENT_TIMESTAMP,
                source TEXT DEFAULT '',
                price_type TEXT DEFAULT ''
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                city TEXT,
                phone TEXT,
                material TEXT
            )
        """)

        for definition in [
            "username TEXT", "password_hash TEXT", "salt TEXT",
            "role TEXT DEFAULT 'user'", "created_at TEXT"
        ]:
            _ensure_column(cursor, "users", definition)

        for definition in [
            "name TEXT", "category TEXT", "price REAL", "unit TEXT",
            "city TEXT", "supplier TEXT", "updated_at TEXT",
            "price_type TEXT DEFAULT 'Price unavailable'",
            "source TEXT DEFAULT ''", "source_url TEXT DEFAULT ''"
        ]:
            _ensure_column(cursor, "materials", definition)

        for definition in [
            "material_id INTEGER", "price REAL", "city TEXT",
            "recorded_at TEXT", "source TEXT DEFAULT ''",
            "price_type TEXT DEFAULT ''"
        ]:
            _ensure_column(cursor, "price_history", definition)

        for definition in [
            "name TEXT", "city TEXT", "phone TEXT", "material TEXT"
        ]:
            _ensure_column(cursor, "suppliers", definition)

        old_columns = _columns(cursor, "materials")

        if "material" in old_columns:
            cursor.execute("""
                UPDATE materials SET name = material
                WHERE name IS NULL OR name = ''
            """)

        if "units" in old_columns:
            cursor.execute("""
                UPDATE materials SET unit = units
                WHERE unit IS NULL OR unit = ''
            """)

        material_columns = _columns(cursor, "materials")
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for name, category, unit in MATERIAL_CATALOGUE:
            exists = cursor.execute("""
                SELECT id FROM materials
                WHERE name = ? AND city = ?
                LIMIT 1
            """, (name, "Tamil Nadu Benchmark")).fetchone()

            if exists:
                continue

            values = {
                "name": name,
                "material": name,
                "category": category,
                "price": None,
                "unit": unit,
                "units": unit,
                "city": "Tamil Nadu Benchmark",
                "supplier": "Price not entered",
                "updated_at": now,
                "price_type": "Price unavailable",
                "source": "Catalogue only - supplier quote required",
                "source_url": ""
            }

            keys = [k for k in values if k in material_columns]
            sql = ", ".join(keys)
            marks = ", ".join(["?"] * len(keys))

            cursor.execute(
                f"INSERT INTO materials ({sql}) VALUES ({marks})",
                tuple(values[k] for k in keys)
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_materials():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, name, category, price, unit, city, supplier,
                   updated_at, price_type, source, source_url
            FROM materials
            ORDER BY category, name, city
        """).fetchall()
        return [dict(row) for row in rows]


def add_material(name, category, price, unit, city, supplier,
                 price_type="Supplier quote",
                 source="Admin-entered quotation", source_url=""):

    if not str(name).strip() or not str(supplier).strip():
        raise ValueError("Material name and supplier are required.")

    price = float(price)
    if price <= 0:
        raise ValueError("Price must be greater than zero.")

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()

    try:
        cursor = conn.cursor()
        available = _columns(cursor, "materials")

        values = {
            "name": name.strip(),
            "material": name.strip(),
            "category": category,
            "price": price,
            "unit": unit,
            "units": unit,
            "city": city,
            "supplier": supplier.strip(),
            "updated_at": now,
            "price_type": price_type,
            "source": source,
            "source_url": source_url
        }

        keys = [k for k in values if k in available]
        columns_sql = ", ".join(keys)
        marks = ", ".join(["?"] * len(keys))

        cursor.execute(
            f"INSERT INTO materials ({columns_sql}) VALUES ({marks})",
            tuple(values[k] for k in keys)
        )

        material_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO price_history
            (material_id, price, city, recorded_at, source, price_type)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (material_id, price, city, now, source, price_type))

        conn.commit()
        return material_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def update_material_price(material_id, new_price, supplier=None,
                          price_type=None, source=None, source_url=None):

    new_price = float(new_price)
    if new_price <= 0:
        raise ValueError("Price must be greater than zero.")

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_connection()

    try:
        cursor = conn.cursor()
        record = cursor.execute("""
            SELECT city, supplier, price_type, source, source_url
            FROM materials WHERE id = ?
        """, (material_id,)).fetchone()

        if record is None:
            return False

        supplier = supplier if supplier is not None else record["supplier"]
        price_type = price_type if price_type is not None else record["price_type"]
        source = source if source is not None else record["source"]
        source_url = source_url if source_url is not None else record["source_url"]

        cursor.execute("""
            UPDATE materials
            SET price = ?, supplier = ?, price_type = ?,
                source = ?, source_url = ?, updated_at = ?
            WHERE id = ?
        """, (new_price, supplier, price_type, source, source_url,
              now, material_id))

        cursor.execute("""
            INSERT INTO price_history
            (material_id, price, city, recorded_at, source, price_type)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (material_id, new_price, record["city"], now,
              source, price_type))

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def delete_material(material_id):
    conn = get_connection()
    try:
        conn.execute(
            "DELETE FROM price_history WHERE material_id = ?",
            (material_id,)
        )
        conn.execute(
            "DELETE FROM materials WHERE id = ?",
            (material_id,)
        )
        conn.commit()
        return True
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_price_history(material_id=None):
    with get_connection() as conn:
        if material_id is None:
            rows = conn.execute(
                "SELECT * FROM price_history ORDER BY recorded_at DESC"
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM price_history WHERE material_id = ? ORDER BY recorded_at DESC",
                (material_id,)
            ).fetchall()
        return [dict(row) for row in rows]


def get_user_count():
    with get_connection() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]


def get_users():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT id, username, role, created_at
            FROM users ORDER BY id
        """).fetchall()
        return [dict(row) for row in rows]


def get_suppliers():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM suppliers ORDER BY name"
        ).fetchall()
        return [dict(row) for row in rows]


def add_supplier(name, city, phone, material):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO suppliers (name, city, phone, material)
            VALUES (?, ?, ?, ?)
        """, (name, city, phone, material))
        conn.commit()
