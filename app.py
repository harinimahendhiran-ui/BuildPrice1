
import hashlib
import secrets
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# BUILDPRICE - COMPLETE SINGLE FILE APPLICATION
# Database, authentication and website are included here.
# ============================================================

st.set_page_config(
    page_title="BuildPrice | Construction Intelligence",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "buildprice.db"

DISTRICTS = [
    "Ariyalur", "Chengalpattu", "Chennai", "Coimbatore",
    "Cuddalore", "Dharmapuri", "Dindigul", "Erode",
    "Kallakurichi", "Kancheepuram", "Karur", "Krishnagiri",
    "Madurai", "Mayiladuthurai", "Nagapattinam",
    "Kanniyakumari", "Namakkal", "Nilgiris", "Perambalur",
    "Pudukkottai", "Ramanathapuram", "Ranipet", "Salem",
    "Sivaganga", "Tenkasi", "Thanjavur", "Theni",
    "Thoothukudi", "Tiruchirappalli", "Tirunelveli",
    "Tirupathur", "Tiruppur", "Tiruvallur",
    "Tiruvannamalai", "Tiruvarur", "Vellore",
    "Viluppuram", "Virudhunagar",
]

CATEGORIES = [
    "Cement & Construction Chemicals",
    "Steel & Reinforcement",
    "Sand & Aggregates",
    "Bricks & Blocks",
    "Ready-Mix Concrete & Precast",
    "Flooring & Tiles",
    "Plumbing Materials",
    "Electrical Materials",
    "Doors, Windows & Wood",
    "Painting Materials",
    "Waterproofing & Roofing",
    "Other",
]

UNITS = [
    "50 kg bag", "25 kg bag", "20 kg bag", "40 kg bag",
    "kg", "ton", "CFT", "100 CFT", "piece", "sq.ft",
    "running ft", "litre", "m³", "3 m length",
    "90 m coil", "bag", "set", "unit",
]

# ============================================================
# COMPLETE MATERIAL CATALOGUE
# ============================================================

MATERIAL_CATALOGUE = [
    ("OPC 53 Grade Cement", "Cement & Construction Chemicals", "50 kg bag"),
    ("OPC 43 Grade Cement", "Cement & Construction Chemicals", "50 kg bag"),
    ("PPC Cement", "Cement & Construction Chemicals", "50 kg bag"),
    ("PSC Cement", "Cement & Construction Chemicals", "50 kg bag"),
    ("White Cement", "Cement & Construction Chemicals", "25 kg bag"),
    ("Tile Adhesive", "Cement & Construction Chemicals", "20 kg bag"),
    ("Wall Putty", "Cement & Construction Chemicals", "20 kg bag"),
    ("Cement Grout", "Cement & Construction Chemicals", "kg"),

    ("TMT Steel 8 mm", "Steel & Reinforcement", "kg"),
    ("TMT Steel 10 mm", "Steel & Reinforcement", "kg"),
    ("TMT Steel 12 mm", "Steel & Reinforcement", "kg"),
    ("TMT Steel 16 mm", "Steel & Reinforcement", "kg"),
    ("TMT Steel 20 mm", "Steel & Reinforcement", "kg"),
    ("TMT Steel 25 mm", "Steel & Reinforcement", "kg"),
    ("Binding Wire", "Steel & Reinforcement", "kg"),
    ("Structural Steel Sections", "Steel & Reinforcement", "kg"),

    ("M-Sand", "Sand & Aggregates", "CFT"),
    ("P-Sand", "Sand & Aggregates", "CFT"),
    ("River Sand", "Sand & Aggregates", "CFT"),
    ("Plastering Sand", "Sand & Aggregates", "CFT"),
    ("20 mm Blue Metal", "Sand & Aggregates", "CFT"),
    ("40 mm Blue Metal", "Sand & Aggregates", "CFT"),
    ("Jelly / Coarse Aggregate", "Sand & Aggregates", "CFT"),
    ("Gravel", "Sand & Aggregates", "CFT"),
    ("Quarry Dust", "Sand & Aggregates", "CFT"),

    ("Red Clay Brick", "Bricks & Blocks", "piece"),
    ("Fly Ash Brick", "Bricks & Blocks", "piece"),
    ("AAC Block", "Bricks & Blocks", "piece"),
    ("Solid Concrete Block", "Bricks & Blocks", "piece"),
    ("Hollow Concrete Block", "Bricks & Blocks", "piece"),
    ("Laterite Block", "Bricks & Blocks", "piece"),
    ("Paver Block", "Bricks & Blocks", "sq.ft"),

    ("Ready Mix Concrete M20", "Ready-Mix Concrete & Precast", "m³"),
    ("Ready Mix Concrete M25", "Ready-Mix Concrete & Precast", "m³"),
    ("Ready Mix Concrete M30", "Ready-Mix Concrete & Precast", "m³"),
    ("Precast Concrete Slab", "Ready-Mix Concrete & Precast", "sq.ft"),
    ("Precast Compound Wall Panel", "Ready-Mix Concrete & Precast", "piece"),

    ("Ceramic Floor Tile", "Flooring & Tiles", "sq.ft"),
    ("Vitrified Floor Tile", "Flooring & Tiles", "sq.ft"),
    ("Double Charge Vitrified Tile", "Flooring & Tiles", "sq.ft"),
    ("Wall Tile", "Flooring & Tiles", "sq.ft"),
    ("Anti-skid Tile", "Flooring & Tiles", "sq.ft"),
    ("Granite Slab", "Flooring & Tiles", "sq.ft"),
    ("Marble Slab", "Flooring & Tiles", "sq.ft"),
    ("Tile Skirting", "Flooring & Tiles", "running ft"),

    ("PVC Water Pipe", "Plumbing Materials", "running ft"),
    ("CPVC Pipe", "Plumbing Materials", "3 m length"),
    ("UPVC Pipe", "Plumbing Materials", "3 m length"),
    ("SWR Pipe", "Plumbing Materials", "3 m length"),
    ("PVC Pipe Fittings", "Plumbing Materials", "piece"),
    ("CPVC Pipe Fittings", "Plumbing Materials", "piece"),
    ("Water Tap / Faucet", "Plumbing Materials", "piece"),
    ("Angle Valve", "Plumbing Materials", "piece"),
    ("Water Closet (WC)", "Plumbing Materials", "piece"),
    ("Wash Basin", "Plumbing Materials", "piece"),
    ("Kitchen Sink", "Plumbing Materials", "piece"),
    ("Overhead Water Tank", "Plumbing Materials", "unit"),
    ("Submersible Pump", "Plumbing Materials", "unit"),

    ("Electrical Copper Wire 1.5 sq.mm", "Electrical Materials", "90 m coil"),
    ("Electrical Copper Wire 2.5 sq.mm", "Electrical Materials", "90 m coil"),
    ("Electrical Copper Wire 4 sq.mm", "Electrical Materials", "90 m coil"),
    ("PVC Electrical Conduit", "Electrical Materials", "running ft"),
    ("Modular Switch", "Electrical Materials", "piece"),
    ("Power Socket", "Electrical Materials", "piece"),
    ("MCB", "Electrical Materials", "piece"),
    ("Distribution Board", "Electrical Materials", "unit"),
    ("LED Ceiling Light", "Electrical Materials", "piece"),
    ("Ceiling Fan", "Electrical Materials", "piece"),
    ("Earthing Kit", "Electrical Materials", "set"),

    ("Flush Door", "Doors, Windows & Wood", "piece"),
    ("Teak Wood Door", "Doors, Windows & Wood", "piece"),
    ("UPVC Window", "Doors, Windows & Wood", "sq.ft"),
    ("Aluminium Window", "Doors, Windows & Wood", "sq.ft"),
    ("Plywood Sheet", "Doors, Windows & Wood", "sheet"),
    ("Laminated Board", "Doors, Windows & Wood", "sheet"),

    ("Interior Emulsion Paint", "Painting Materials", "litre"),
    ("Exterior Emulsion Paint", "Painting Materials", "litre"),
    ("Wall Primer", "Painting Materials", "litre"),
    ("Enamel Paint", "Painting Materials", "litre"),
    ("Wood Polish", "Painting Materials", "litre"),

    ("Waterproofing Chemical", "Waterproofing & Roofing", "litre"),
    ("Bituminous Waterproofing Membrane", "Waterproofing & Roofing", "sq.ft"),
    ("Terrace Waterproof Coating", "Waterproofing & Roofing", "litre"),
    ("Roofing Sheet", "Waterproofing & Roofing", "sq.ft"),
    ("Roof Tile", "Waterproofing & Roofing", "piece"),

    ("Screw and Fastener", "Other", "piece"),
    ("Nails", "Other", "kg"),
    ("Construction Safety Net", "Other", "sq.ft"),
]

# ============================================================
# PRESENTATION DEMO PRICES - NOT LIVE MARKET RATES
# ============================================================

DEMO_PRICES = {
    "OPC 53 Grade Cement": (430.0, "50 kg bag"),
    "OPC 43 Grade Cement": (415.0, "50 kg bag"),
    "PPC Cement": (395.0, "50 kg bag"),
    "TMT Steel 8 mm": (70.0, "kg"),
    "TMT Steel 10 mm": (68.0, "kg"),
    "TMT Steel 12 mm": (67.0, "kg"),
    "M-Sand": (55.0, "CFT"),
    "P-Sand": (65.0, "CFT"),
    "20 mm Blue Metal": (48.0, "CFT"),
    "Red Clay Brick": (10.0, "piece"),
    "AAC Block": (75.0, "piece"),
    "Ready Mix Concrete M20": (6500.0, "m³"),
    "Vitrified Floor Tile": (65.0, "sq.ft"),
    "Interior Emulsion Paint": (220.0, "litre"),
}


# ============================================================
# DATABASE CONNECTION AND HELPERS
# ============================================================

def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 20000")
    return conn


def table_columns(cursor, table):
    return {
        row["name"]
        for row in cursor.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()
    }


def ensure_column(cursor, table, definition):
    column = definition.split()[0]

    if column not in table_columns(cursor, table):
        cursor.execute(
            f"ALTER TABLE {table} ADD COLUMN {definition}"
        )


def insert_dynamic(cursor, table, values):
    available = table_columns(cursor, table)
    keys = [key for key in values if key in available]

    columns_sql = ", ".join(keys)
    marks = ", ".join(["?"] * len(keys))

    cursor.execute(
        f"INSERT INTO {table} ({columns_sql}) VALUES ({marks})",
        tuple(values[key] for key in keys),
    )

    return cursor.lastrowid


def add_history(
    cursor,
    material_id,
    price,
    city,
    source,
    price_type,
    recorded_at=None,
):
    insert_dynamic(
        cursor,
        "price_history",
        {
            "material_id": material_id,
            "price": float(price),
            "city": city,
            "recorded_at": recorded_at or datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "source": source or "",
            "price_type": price_type or "",
        },
    )


# ============================================================
# DATABASE INITIALIZATION AND SAFE MIGRATION
# ============================================================

def initialize_database():
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cur.execute("""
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

        cur.execute("""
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

        cur.execute("""
            CREATE TABLE IF NOT EXISTS suppliers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                city TEXT,
                phone TEXT,
                material TEXT
            )
        """)

        # Migrate old user tables.
        for definition in [
            "username TEXT",
            "password_hash TEXT",
            "salt TEXT",
            "role TEXT DEFAULT 'user'",
            "created_at TEXT",
        ]:
            ensure_column(cur, "users", definition)

        # Migrate old material tables.
        for definition in [
            "name TEXT",
            "category TEXT",
            "price REAL",
            "unit TEXT",
            "city TEXT",
            "supplier TEXT",
            "updated_at TEXT",
            "price_type TEXT DEFAULT 'Price unavailable'",
            "source TEXT DEFAULT ''",
            "source_url TEXT DEFAULT ''",
        ]:
            ensure_column(cur, "materials", definition)

        # Migrate old history tables.
        for definition in [
            "material_id INTEGER",
            "price REAL",
            "city TEXT",
            "recorded_at TEXT",
            "source TEXT DEFAULT ''",
            "price_type TEXT DEFAULT ''",
        ]:
            ensure_column(cur, "price_history", definition)

        for definition in [
            "name TEXT", "city TEXT", "phone TEXT", "material TEXT"
        ]:
            ensure_column(cur, "suppliers", definition)

        # Support older database column names.
        old_columns = table_columns(cur, "materials")

        if "material" in old_columns:
            cur.execute("""
                UPDATE materials
                SET name = material
                WHERE name IS NULL OR name = ''
            """)

        if "units" in old_columns:
            cur.execute("""
                UPDATE materials
                SET unit = units
                WHERE unit IS NULL OR unit = ''
            """)

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Add catalogue entries without inventing prices.
        for name, category, unit in MATERIAL_CATALOGUE:
            found = cur.execute("""
                SELECT id FROM materials
                WHERE name = ?
                  AND city = 'Tamil Nadu Benchmark'
                LIMIT 1
            """, (name,)).fetchone()

            if not found:
                insert_dynamic(
                    cur,
                    "materials",
                    {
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
                        "source_url": "",
                    },
                )

        # Add demo prices only where there is no existing price.
        for name, (demo_price, unit) in DEMO_PRICES.items():
            row = cur.execute("""
                SELECT id, price, price_type
                FROM materials
                WHERE name = ?
                  AND city = 'Tamil Nadu Benchmark'
                LIMIT 1
            """, (name,)).fetchone()

            if row is None:
                continue

            material_id = row["id"]
            existing_price = row["price"]
            is_demo_record = False

            if existing_price is None or float(existing_price) <= 0:
                cur.execute("""
                    UPDATE materials
                    SET price = ?,
                        unit = ?,
                        supplier = 'DEMO DATA',
                        updated_at = ?,
                        price_type = 'Demo - presentation only',
                        source = 'Illustrative demo value - NOT a live market quote'
                    WHERE id = ?
                """, (demo_price, unit, now, material_id))

                is_demo_record = True

            elif row["price_type"] == "Demo - presentation only":
                is_demo_record = True

            history_count = cur.execute("""
                SELECT COUNT(*)
                FROM price_history
                WHERE material_id = ?
            """, (material_id,)).fetchone()[0]

            # Simulated graph points are inserted only for demo records.
            if history_count == 0 and is_demo_record:
                for days_ago, factor in [
                    (30, 0.94),
                    (15, 0.97),
                    (0, 1.00),
                ]:
                    stamp = datetime.now() - timedelta(days=days_ago)

                    add_history(
                        cur,
                        material_id,
                        round(demo_price * factor, 2),
                        "Tamil Nadu Benchmark",
                        "Simulated demo trend - presentation only",
                        "Demo - presentation only",
                        stamp.strftime("%Y-%m-%d %H:%M:%S"),
                    )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# DATABASE READ AND WRITE FUNCTIONS
# ============================================================

def get_materials():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT *
            FROM materials
            ORDER BY category, name, city
        """).fetchall()

        result = []

        for row in rows:
            item = dict(row)

            item["name"] = (
                item.get("name")
                or item.get("material")
                or "Unnamed material"
            )

            item["unit"] = (
                item.get("unit")
                or item.get("units")
                or "unit"
            )

            item.setdefault("price_type", "Price unavailable")
            item.setdefault("source", "")
            item.setdefault("source_url", "")

            result.append(item)

        return result

    finally:
        conn.close()


def get_price_history(material_id=None):
    conn = get_connection()

    try:
        if material_id is None:
            rows = conn.execute("""
                SELECT h.*, m.name AS material_name
                FROM price_history h
                LEFT JOIN materials m ON m.id = h.material_id
                ORDER BY h.recorded_at DESC
            """).fetchall()

        else:
            rows = conn.execute("""
                SELECT h.*, m.name AS material_name
                FROM price_history h
                LEFT JOIN materials m ON m.id = h.material_id
                WHERE h.material_id = ?
                ORDER BY h.recorded_at DESC
            """, (material_id,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def get_users():
    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT id, username, role, created_at
            FROM users
            ORDER BY id
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()


def add_material(
    name,
    category,
    price,
    unit,
    city,
    supplier,
    price_type="Supplier quote",
    source="Admin-entered supplier quote",
    source_url="",
):
    name = str(name).strip()
    supplier = str(supplier).strip()
    price = float(price)

    if not name or not supplier:
        raise ValueError("Enter material name and supplier name.")

    if price <= 0:
        raise ValueError("Price must be greater than zero.")

    conn = get_connection()

    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        material_id = insert_dynamic(
            conn.cursor(),
            "materials",
            {
                "name": name,
                "material": name,
                "category": category,
                "price": price,
                "unit": unit,
                "units": unit,
                "city": city,
                "supplier": supplier,
                "updated_at": now,
                "price_type": price_type,
                "source": source,
                "source_url": source_url,
            },
        )

        add_history(
            conn.cursor(),
            material_id,
            price,
            city,
            source,
            price_type,
            now,
        )

        conn.commit()
        return material_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def update_material_price(
    material_id,
    new_price,
    supplier=None,
    price_type=None,
    source=None,
    source_url=None,
):
    new_price = float(new_price)

    if new_price <= 0:
        raise ValueError("Price must be greater than zero.")

    conn = get_connection()

    try:
        cur = conn.cursor()

        row = cur.execute("""
            SELECT *
            FROM materials
            WHERE id = ?
        """, (material_id,)).fetchone()

        if row is None:
            return False

        old = dict(row)

        new_supplier = (
            supplier if supplier is not None
            else old.get("supplier")
        )

        new_type = (
            price_type if price_type is not None
            else old.get("price_type")
        )

        new_source = (
            source if source is not None
            else old.get("source")
        )

        new_url = (
            source_url if source_url is not None
            else old.get("source_url")
        )

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cur.execute("""
            UPDATE materials
            SET price = ?,
                supplier = ?,
                price_type = ?,
                source = ?,
                source_url = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            new_price,
            new_supplier,
            new_type,
            new_source,
            new_url,
            now,
            material_id,
        ))

        add_history(
            cur,
            material_id,
            new_price,
            old.get("city"),
            new_source,
            new_type,
            now,
        )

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
            (material_id,),
        )

        conn.execute(
            "DELETE FROM materials WHERE id = ?",
            (material_id,),
        )

        conn.commit()
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# LOGIN AND AUTHENTICATION
# ============================================================

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200_000,
    ).hex()


def create_account(username, password):
    username = (username or "").strip()

    if not username or not password:
        return False, "Username and password are required."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    salt = secrets.token_hex(16)
    encoded = hash_password(password, salt)

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (?, ?, ?, 'user')
        """, (username, encoded, salt))

        conn.commit()
        return True, "Account created successfully."

    except sqlite3.IntegrityError:
        conn.rollback()
        return False, "Username already exists."

    except sqlite3.Error as exc:
        conn.rollback()
        return False, f"Database error: {exc}"

    finally:
        conn.close()


def authenticate(username, password):
    username = (username or "").strip()

    if not username or not password:
        return None

    conn = get_connection()

    try:
        user = conn.execute("""
            SELECT id, username, password_hash, salt, role
            FROM users
            WHERE username = ?
        """, (username,)).fetchone()

        if user is None:
            return None

        entered = hash_password(password, user["salt"])

        if secrets.compare_digest(
            entered,
            user["password_hash"],
        ):
            return {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"],
            }

        return None

    finally:
        conn.close()


def admin_exists():
    conn = get_connection()

    try:
        count = conn.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE role = 'admin'
        """).fetchone()[0]

        return count > 0

    finally:
        conn.close()


def create_first_admin(username, password):
    username = (username or "").strip()

    if not username or not password:
        return False, "Username and password are required."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    salt = secrets.token_hex(16)
    encoded = hash_password(password, salt)

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        count = conn.execute("""
            SELECT COUNT(*)
            FROM users
            WHERE role = 'admin'
        """).fetchone()[0]

        if count:
            conn.rollback()
            return False, "An admin account already exists."

        conn.execute("""
            INSERT INTO users
            (username, password_hash, salt, role)
            VALUES (?, ?, ?, 'admin')
        """, (username, encoded, salt))

        conn.commit()
        return True, "Admin account created successfully."

    except sqlite3.IntegrityError:
        conn.rollback()
        return False, "Username already exists."

    except sqlite3.Error as exc:
        conn.rollback()
        return False, f"Database error: {exc}"

    finally:
        conn.close()


# ============================================================
# INITIALIZE DATABASE
# ============================================================

try:
    initialize_database()

except Exception as exc:
    st.error("BuildPrice database initialization failed.")
    st.exception(exc)
    st.stop()


# ============================================================
# PROFESSIONAL BLACK + NEON BLUE DESIGN
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: Inter, sans-serif !important;
}

.stApp {
    background:
        radial-gradient(
            ellipse at 8% 0%,
            rgba(0,150,255,.19),
            transparent 36%
        ),
        radial-gradient(
            ellipse at 92% 10%,
            rgba(0,86,190,.13),
            transparent 32%
        ),
        #03060D !important;
    color: #F4F9FF !important;
}

header[data-testid="stHeader"] {
    background: rgba(3,6,13,.85) !important;
}

.block-container {
    max-width: 1520px;
    padding-top: 1.35rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: #25C6FF !important;
    font-weight: 800 !important;
}

p, li, label, [data-testid="stMarkdownContainer"] {
    color: #EAF4FF;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg,#10233B,#081525);
    border: 1px solid #00AFFF;
    border-radius: 16px;
    padding: 17px;
    box-shadow: 0 0 15px rgba(0,180,255,.12);
}

div[data-testid="stMetricLabel"] {
    color: #D6ECFF !important;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(110deg,#006BCE,#00AFFF) !important;
    color: #FFFFFF !important;
    border: 1px solid #55D8FF !important;
    border-radius: 10px !important;
    min-height: 43px;
    font-weight: 800 !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    box-shadow: 0 0 20px rgba(0,190,255,.4) !important;
    border-color: #FFFFFF !important;
}

div[data-baseweb="input"] input,
div[data-baseweb="textarea"] textarea,
div[data-baseweb="select"] > div {
    background: #081525 !important;
    color: #FFFFFF !important;
    border-color: #258BCC !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #168FD0 !important;
    border-radius: 12px;
}

div[data-testid="stTabs"] button {
    color: #D5EAFF !important;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #29C8FF !important;
    border-bottom: 3px solid #00BFFF !important;
}

div[role="radiogroup"] label {
    background: #0B1728 !important;
    color: #FFFFFF !important;
    border: 1px solid #176A9C !important;
    border-radius: 9px;
    padding: 7px 12px;
}

.bp-hero {
    background: linear-gradient(115deg,#102B49,#071426);
    border: 1px solid #00BFFF;
    border-radius: 20px;
    padding: 27px 30px;
    margin-bottom: 22px;
    box-shadow: 0 0 20px rgba(0,174,255,.12);
}

.bp-brand {
    color: #29C8FF;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: .18em;
}

.bp-hero h1 {
    margin: 8px 0 5px;
}

.bp-hero p {
    color: #D5E9FA;
    margin: 0;
}

.bp-note {
    background: #0B1B2D;
    color: #F2F8FF;
    border: 1px solid #169DE0;
    border-left: 4px solid #00C5FF;
    border-radius: 10px;
    padding: 13px 15px;
    margin: 10px 0 18px;
}

.bp-card {
    background: linear-gradient(145deg,#11243C,#081525);
    border: 1px solid #178BCC;
    border-radius: 15px;
    padding: 20px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# COMMON UI HELPERS
# ============================================================

def hero(title, subtitle):
    st.markdown(
        f"""
        <div class="bp-hero">
            <div class="bp-brand">
                BUILDPRICE / CONSTRUCTION INTELLIGENCE
            </div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def money(value):
    try:
        if pd.isna(value) or float(value) <= 0:
            return "Price unavailable"

        return f"₹{float(value):,.2f}"

    except (TypeError, ValueError):
        return "Price unavailable"


def plotly_theme(fig, height=430):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F0F7FF", family="Inter"),
        margin=dict(l=15, r=15, t=60, b=20),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )

    fig.update_xaxes(
        gridcolor="#1B3048",
        zerolinecolor="#1B3048",
    )

    fig.update_yaxes(
        gridcolor="#1B3048",
        zerolinecolor="#1B3048",
    )

    return fig


def material_dataframe():
    df = pd.DataFrame(get_materials())

    required = [
        "id", "name", "category", "price", "unit",
        "city", "supplier", "updated_at",
        "price_type", "source", "source_url",
    ]

    if df.empty:
        return pd.DataFrame(columns=required)

    for column in required:
        if column not in df.columns:
            df[column] = None

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    df["price_type"] = df["price_type"].fillna(
        "Price unavailable"
    )

    df["source"] = df["source"].fillna("")

    return df[required]


def read_history_dataframe():
    return pd.DataFrame(get_price_history())


# ============================================================
# LOGIN / SIGNUP PAGE
# ============================================================

def login_page():

    hero(
        "Build smarter. Estimate better.",
        "Construction materials, price analysis and home planning in one workspace."
    )

    left, right = st.columns(
        [1.05, 1],
        gap="large"
    )

    with left:

        st.markdown("""
        <div class="bp-card">
            <h3>Material Intelligence</h3>
            <p>Materials from foundation to finishing.</p>

            <h3>Project Estimation</h3>
            <p>Preliminary estimates for 1BHK to 4BHK homes.</p>

            <h3>Price Analytics</h3>
            <p>Price comparison and presentation charts.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(
            '<div class="bp-note">'
            'Demo prices and simulated history are for presentation only. '
            'They are not live supplier quotations.'
            '</div>',
            unsafe_allow_html=True
        )

    with right:

        login_tab, signup_tab, admin_tab = st.tabs([
            "User / Admin Login",
            "Create Account",
            "First Admin Setup",
        ])

        with login_tab:

            with st.form("login_form"):

                username = st.text_input("Username")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                submit = st.form_submit_button(
                    "SIGN IN",
                    use_container_width=True
                )

            if submit:

                user = authenticate(
                    username,
                    password
                )

                if user:
                    st.session_state.user = user
                    st.rerun()

                else:
                    st.error(
                        "Username or password is incorrect."
                    )

        with signup_tab:

            with st.form("signup_form"):

                new_username = st.text_input(
                    "Choose username"
                )

                new_password = st.text_input(
                    "Create password (8+ characters)",
                    type="password"
                )

                confirm = st.text_input(
                    "Confirm password",
                    type="password"
                )

                signup = st.form_submit_button(
                    "CREATE USER ACCOUNT",
                    use_container_width=True
                )

            if signup:

                if new_password != confirm:
                    st.error("Passwords do not match.")

                else:
                    ok, message = create_account(
                        new_username,
                        new_password
                    )

                    (st.success if ok else st.error)(message)

        with admin_tab:

            if admin_exists():

                st.info(
                    "An admin account already exists. "
                    "Use User / Admin Login."
                )

            else:

                st.warning(
                    "Create the first admin only for your private "
                    "local project. Disable this setup before public deployment."
                )

                with st.form("first_admin_form"):

                    admin_name = st.text_input(
                        "Admin username"
                    )

                    admin_password = st.text_input(
                        "Admin password (8+ characters)",
                        type="password"
                    )

                    admin_confirm = st.text_input(
                        "Confirm admin password",
                        type="password"
                    )

                    create_admin = st.form_submit_button(
                        "CREATE FIRST ADMIN",
                        use_container_width=True
                    )

                if create_admin:

                    if admin_password != admin_confirm:
                        st.error("Passwords do not match.")

                    else:
                        ok, message = create_first_admin(
                            admin_name,
                            admin_password
                        )

                        (st.success if ok else st.error)(message)


# ============================================================
# DASHBOARD
# ============================================================

def dashboard():

    df = material_dataframe()

    hero(
        "Construction Overview",
        "Material catalogue, demo prices and project analytics."
    )

    priced = (
        df[df["price"].notna() & (df["price"] > 0)].copy()
        if not df.empty else df
    )

    material_count = (
        int(df["name"].nunique()) if not df.empty else 0
    )

    category_count = (
        int(df["category"].nunique()) if not df.empty else 0
    )

    demo_count = (
        int((priced["price_type"] == "Demo - presentation only").sum())
        if not priced.empty else 0
    )

    supplier_count = (
        int((priced["price_type"] == "Supplier quote").sum())
        if not priced.empty else 0
    )

    m1, m2, m3, m4 = st.columns(4)

    m1.metric("Material Types", f"{material_count:,}")
    m2.metric("Categories", f"{category_count:,}")
    m3.metric("Demo Price Records", f"{demo_count:,}")
    m4.metric("Admin Supplier Quotes", f"{supplier_count:,}")

    st.markdown(
        '<div class="bp-note">'
        '<b>DEMO DATA – PRESENTATION ONLY.</b> '
        'Sample values and simulated trends are illustrative, '
        'not real-time market prices.'
        '</div>',
        unsafe_allow_html=True
    )

    if priced.empty:
        st.warning("No price records are available.")
        return

    chart_left, chart_right = st.columns([1.15, 1])

    with chart_left:

        st.subheader("Material Price Comparison")

        category = st.selectbox(
            "Select category",
            sorted(priced["category"].dropna().unique()),
            key="dash_category"
        )

        data = priced[
            priced["category"] == category
        ].copy()

        fig = px.bar(
            data,
            x="name",
            y="price",
            color="price_type",
            hover_data=[
                "unit",
                "city",
                "supplier"
            ],
            labels={
                "name": "Material",
                "price": "Price (₹)",
                "price_type": "Record Type"
            },
            title=f"{category} – Illustrative Values"
        )

        fig.update_layout(xaxis_tickangle=-30)

        st.plotly_chart(
            plotly_theme(fig, 440),
            use_container_width=True
        )

    with chart_right:

        st.subheader("Material Catalogue Distribution")

        counts = (
            df.groupby("category")["name"]
            .count()
            .reset_index(name="Materials")
        )

        fig2 = px.pie(
            counts,
            names="category",
            values="Materials",
            hole=0.58,
            title="Category Distribution"
        )

        st.plotly_chart(
            plotly_theme(fig2, 440),
            use_container_width=True
        )

    st.subheader("Latest Price Records")

    view = priced[
        [
            "name", "category", "price", "unit",
            "city", "supplier", "price_type", "updated_at"
        ]
    ].copy()

    view.rename(
        columns={
            "name": "Material",
            "category": "Category",
            "price": "Price (₹)",
            "unit": "Unit",
            "city": "Location",
            "supplier": "Supplier",
            "price_type": "Data Label",
            "updated_at": "Updated",
        },
        inplace=True
    )

    st.dataframe(
        view,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# MATERIAL TRACKER
# ============================================================

def material_tracker():

    hero(
        "Material Price Tracker",
        "Browse the material catalogue from foundation to finishing."
    )

    df = material_dataframe()

    if df.empty:
        st.info("No material catalogue records found.")
        return

    c1, c2, c3 = st.columns([1.2, 1, 1])

    search = c1.text_input(
        "Search Material",
        placeholder="Cement, steel, tiles, pipe..."
    )

    categories = [
        "All categories"
    ] + sorted(
        df["category"].dropna().unique().tolist()
    )

    category = c2.selectbox(
        "Category",
        categories
    )

    locations = [
        "All locations",
        "Tamil Nadu Benchmark"
    ] + DISTRICTS

    location = c3.selectbox(
        "District / Reference",
        locations
    )

    if search:
        df = df[
            df["name"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if category != "All categories":
        df = df[df["category"] == category]

    if location != "All locations":
        df = df[df["city"] == location]

    st.caption(
        f"Showing {len(df):,} catalogue / price records."
    )

    output = df[
        [
            "name", "category", "price", "unit",
            "city", "supplier", "price_type",
            "source", "updated_at"
        ]
    ].copy()

    output["price"] = output["price"].apply(money)

    output.rename(
        columns={
            "name": "Material",
            "category": "Category",
            "price": "Price",
            "unit": "Unit",
            "city": "Location",
            "supplier": "Supplier",
            "price_type": "Data Label",
            "source": "Source",
            "updated_at": "Updated",
        },
        inplace=True
    )

    st.dataframe(
        output,
        use_container_width=True,
        hide_index=True,
        height=570
    )

    st.caption(
        "Demo values are illustrative. An unavailable price means "
        "no quotation has been entered."
    )


# ============================================================
# PRICE COMPARISON
# ============================================================

def price_comparison():

    hero(
        "Price Comparison",
        "Compare the available values for a selected material."
    )

    df = material_dataframe()

    priced = (
        df[df["price"].notna() & (df["price"] > 0)].copy()
        if not df.empty else df
    )

    if priced.empty:
        st.info("No price records available yet.")
        return

    chosen = st.selectbox(
        "Select Material",
        sorted(priced["name"].unique().tolist())
    )

    selected = priced[
        priced["name"] == chosen
    ].copy()

    fig = px.bar(
        selected,
        x="city",
        y="price",
        color="price_type",
        hover_data=[
            "unit",
            "supplier",
            "source"
        ],
        title=f"{chosen} – Price Records",
        labels={
            "city": "Location",
            "price": "Price (₹)"
        }
    )

    st.plotly_chart(
        plotly_theme(fig, 420),
        use_container_width=True
    )

    selected["price_display"] = selected["price"].apply(money)

    st.dataframe(
        selected[
            [
                "city",
                "price_display",
                "unit",
                "supplier",
                "price_type",
                "source",
                "updated_at"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Compare only records with the same unit and specification. "
        "Demo prices are not supplier offers."
    )


# ============================================================
# CONSTRUCTION COST ESTIMATOR
# ============================================================

def cost_estimator():

    hero(
        "Construction Cost Estimator",
        "Preliminary project budget for a 1BHK–4BHK home."
    )

    left, right = st.columns(2)

    with left:

        district = st.selectbox(
            "Tamil Nadu District",
            DISTRICTS,
            index=DISTRICTS.index("Coimbatore")
        )

        bhk = st.selectbox(
            "House Configuration",
            ["1 BHK", "2 BHK", "3 BHK", "4 BHK"]
        )

        floors = st.selectbox(
            "Number of Floors",
            [1, 2, 3, 4]
        )

        defaults = {
            "1 BHK": 650,
            "2 BHK": 950,
            "3 BHK": 1350,
            "4 BHK": 1750
        }

        area = st.number_input(
            "Built-up Area per Floor (sq.ft)",
            min_value=300,
            max_value=15000,
            value=defaults[bhk],
            step=50
        )

    with right:

        quality = st.selectbox(
            "Construction Quality",
            ["Basic", "Standard", "Premium"]
        )

        planning_rates = {
            "Basic": 1836,
            "Standard": 2250,
            "Premium": 2856
        }

        rate = planning_rates[quality]

        st.metric(
            "Illustrative Planning Rate",
            f"₹{rate:,} / sq.ft"
        )

        contingency_pct = st.slider(
            "Contingency Allowance (%)",
            0,
            15,
            5
        )

    if st.button(
        "CALCULATE PROJECT ESTIMATE",
        use_container_width=True
    ):

        total_area = int(area * floors)

        base = total_area * rate

        contingency = (
            base * contingency_pct / 100
        )

        total = base + contingency

        a, b, c = st.columns(3)

        a.metric(
            "Built-up Area",
            f"{total_area:,} sq.ft"
        )

        b.metric(
            "Base Budget",
            money(base)
        )

        c.metric(
            "Estimated Total",
            money(total)
        )

        breakdown = pd.DataFrame({
            "Cost Component": [
                "Base Construction",
                f"Contingency ({contingency_pct}%)",
                "Estimated Total"
            ],
            "Amount (₹)": [
                base,
                contingency,
                total
            ]
        })

        st.dataframe(
            breakdown,
            use_container_width=True,
            hide_index=True
        )

        st.info(
            f"{bhk} · {floors} floor(s) · "
            f"{quality} · {district}. "
            "This is an illustrative planning estimate, "
            "not a contractor quotation."
        )


# ============================================================
# SUPPLIER FINDER
# ============================================================

def supplier_finder():

    hero(
        "Supplier Finder",
        "View supplier quotations entered by the administrator."
    )

    df = material_dataframe()

    if df.empty:
        st.info("No material records are available.")
        return

    df = df[
        (df["city"] != "Tamil Nadu Benchmark")
        & (df["supplier"].notna())
    ]

    if df.empty:
        st.info(
            "No local supplier quotations have been entered yet. "
            "Demo benchmark records are not local supplier listings."
        )
        return

    c1, c2 = st.columns(2)

    district = c1.selectbox(
        "District",
        ["All districts"]
        + sorted(df["city"].dropna().unique().tolist())
    )

    material = c2.selectbox(
        "Material",
        ["All materials"]
        + sorted(df["name"].dropna().unique().tolist())
    )

    if district != "All districts":
        df = df[df["city"] == district]

    if material != "All materials":
        df = df[df["name"] == material]

    st.dataframe(
        df[
            [
                "supplier", "city", "name",
                "price", "unit", "source", "updated_at"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# PRICE HISTORY
# ============================================================

def price_history_page():

    hero(
        "Price History",
        "Review recorded supplier updates and simulated demo trends."
    )

    history = read_history_dataframe()

    if history.empty:
        st.info("No price history exists yet.")
        return

    if "material_name" not in history.columns:
        st.info("Material names are not available in history.")
        return

    names = sorted(
        history["material_name"].dropna().unique().tolist()
    )

    if not names:
        st.info("No named price history records.")
        return

    selected = st.selectbox(
        "Select Material",
        names
    )

    data = history[
        history["material_name"] == selected
    ].copy()

    data["recorded_at"] = pd.to_datetime(
        data["recorded_at"],
        errors="coerce"
    )

    data["price"] = pd.to_numeric(
        data["price"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["recorded_at", "price"]
    )

    if data.empty:
        st.info("No valid history points are available.")
        return

    data = data.sort_values("recorded_at")

    fig = px.line(
        data,
        x="recorded_at",
        y="price",
        color="city",
        markers=True,
        title=f"{selected} – Recorded / Simulated History",
        hover_data=["source", "price_type"]
    )

    st.plotly_chart(
        plotly_theme(fig, 430),
        use_container_width=True
    )

    if data["price_type"].astype(str).str.contains(
        "Demo",
        case=False
    ).any():

        st.warning(
            "This chart includes simulated demo history for "
            "presentation only. It is not actual market history."
        )

    st.dataframe(
        data.sort_values(
            "recorded_at",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 3D HOUSE MODEL
# ============================================================

def add_room_mesh(
    fig,
    x,
    y,
    width,
    depth,
    label,
    color
):

    z0, z1 = 0.05, 2.8

    vertices = [
        (x, y, z0),
        (x + width, y, z0),
        (x + width, y + depth, z0),
        (x, y + depth, z0),
        (x, y, z1),
        (x + width, y, z1),
        (x + width, y + depth, z1),
        (x, y + depth, z1),
    ]

    faces = [
        (0,1,2), (0,2,3),
        (4,5,6), (4,6,7),
        (0,1,5), (0,5,4),
        (1,2,6), (1,6,5),
        (2,3,7), (2,7,6),
        (3,0,4), (3,4,7)
    ]

    ii, jj, kk = zip(*faces)

    fig.add_trace(go.Mesh3d(
        x=[v[0] for v in vertices],
        y=[v[1] for v in vertices],
        z=[v[2] for v in vertices],
        i=ii,
        j=jj,
        k=kk,
        color=color,
        opacity=0.13,
        flatshading=True,
        showscale=False,
        hovertemplate=f"{label}<extra></extra>",
        name=label
    ))

    edges = [
        (0,1), (1,2), (2,3), (3,0),
        (4,5), (5,6), (6,7), (7,4),
        (0,4), (1,5), (2,6), (3,7)
    ]

    for a, b in edges:

        fig.add_trace(go.Scatter3d(
            x=[
                vertices[a][0],
                vertices[b][0]
            ],
            y=[
                vertices[a][1],
                vertices[b][1]
            ],
            z=[
                vertices[a][2],
                vertices[b][2]
            ],
            mode="lines",
            line=dict(
                color=color,
                width=5
            ),
            hoverinfo="skip",
            showlegend=False
        ))

    fig.add_trace(go.Scatter3d(
        x=[x + width / 2],
        y=[y + depth / 2],
        z=[z1 + 0.18],
        mode="text",
        text=[label],
        textfont=dict(
            color="#FFFFFF",
            size=11
        ),
        showlegend=False,
        hoverinfo="skip"
    ))


def create_house_model(bhk):

    rooms = [
        (0, 0, 6, 5, "Living Room", "#00BFFF"),
        (6, 0, 4, 5, "Kitchen", "#208CFF"),
        (0, 5, 5, 4, "Bedroom 1", "#166DDF"),
        (5, 5, 5, 4, "Bath / Utility", "#39C8FF"),
    ]

    if bhk in ("2 BHK", "3 BHK", "4 BHK"):
        rooms.append(
            (10, 0, 5, 4.5, "Bedroom 2", "#087BCE")
        )

    if bhk in ("3 BHK", "4 BHK"):
        rooms.append(
            (10, 4.5, 5, 4.5, "Bedroom 3", "#269FFF")
        )

    if bhk == "4 BHK":
        rooms.append(
            (15, 0, 5, 4.5, "Bedroom 4", "#54D5FF")
        )

    max_x = max(
        x + w for x, y, w, d, label, color in rooms
    )

    max_y = max(
        y + d for x, y, w, d, label, color in rooms
    )

    fig = go.Figure()

    fig.add_trace(go.Mesh3d(
        x=[0, max_x, max_x, 0],
        y=[0, 0, max_y, max_y],
        z=[0, 0, 0, 0],
        i=[0, 0],
        j=[1, 2],
        k=[2, 3],
        color="#0D3153",
        opacity=0.8,
        showscale=False,
        hoverinfo="skip",
        name="Floor Slab"
    ))

    for room in rooms:
        add_room_mesh(fig, *room)

    fig.update_layout(
        height=590,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#FFFFFF"),
        scene=dict(
            bgcolor="rgba(0,0,0,0)",
            aspectmode="data",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            camera=dict(
                eye=dict(
                    x=1.7,
                    y=1.7,
                    z=1.25
                )
            )
        ),
        margin=dict(l=0, r=0, t=10, b=0),
        showlegend=False
    )

    return fig


def home_models():

    hero(
        "3D Architectural Studio",
        "Explore conceptual 3D room layouts from 1BHK to 4BHK."
    )

    left, right = st.columns([1, 2])

    with left:

        bhk = st.selectbox(
            "Choose House Model",
            ["1 BHK", "2 BHK", "3 BHK", "4 BHK"]
        )

        st.markdown(
            f"""
            <div class="bp-card">
                <h3>{bhk}</h3>
                <p>Interactive conceptual room layout</p>
                <p>Drag to rotate · Scroll to zoom</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with right:

        st.plotly_chart(
            create_house_model(bhk),
            use_container_width=True,
            config={
                "scrollZoom": True,
                "displayModeBar": True,
                "displaylogo": False
            }
        )

    st.caption(
        "Illustrative space-planning view only. "
        "It is not a measured architectural plan."
    )


# ============================================================
# ADMIN PANEL
# ============================================================

def admin_panel():

    hero(
        "Administrator Control Center",
        "Manage materials and district supplier quotations."
    )

    tabs = st.tabs([
        "Overview",
        "Add Material / Quote",
        "Update Price",
        "Delete Record",
        "Users"
    ])

    # ---------------- OVERVIEW ----------------

    with tabs[0]:

        df = material_dataframe()
        users = pd.DataFrame(get_users())

        a, b, c = st.columns(3)

        a.metric("Material Records", len(df))
        b.metric("Registered Users", len(users))

        c.metric(
            "District Supplier Quotes",
            int(
                (df["city"] != "Tamil Nadu Benchmark").sum()
            ) if not df.empty else 0
        )

        if not df.empty:

            st.dataframe(
                df.head(20),
                use_container_width=True,
                hide_index=True
            )

    # ---------------- ADD MATERIAL ----------------

    with tabs[1]:

        with st.form("add_material_form"):

            c1, c2 = st.columns(2)

            with c1:

                name = st.text_input("Material Name")

                category = st.selectbox(
                    "Category",
                    CATEGORIES
                )

                price = st.number_input(
                    "Price (₹)",
                    min_value=0.01,
                    value=1.0,
                    step=1.0
                )

                unit = st.selectbox(
                    "Unit",
                    UNITS
                )

            with c2:

                district = st.selectbox(
                    "Tamil Nadu District",
                    DISTRICTS
                )

                supplier = st.text_input(
                    "Supplier / Dealer Name"
                )

                source = st.text_input(
                    "Source / Quotation Reference",
                    value="Admin-entered supplier quotation"
                )

                source_url = st.text_input(
                    "Source URL (optional)"
                )

            save = st.form_submit_button(
                "SAVE SUPPLIER QUOTE",
                use_container_width=True
            )

        if save:

            if not name.strip() or not supplier.strip():
                st.error(
                    "Enter both material and supplier names."
                )

            else:

                try:

                    add_material(
                        name,
                        category,
                        price,
                        unit,
                        district,
                        supplier,
                        "Supplier quote",
                        source,
                        source_url
                    )

                    st.success(
                        "Supplier quote saved and price history recorded."
                    )

                    st.rerun()

                except Exception as exc:
                    st.error(f"Could not save record: {exc}")

    # ---------------- UPDATE PRICE ----------------

    with tabs[2]:

        df = material_dataframe()

        if df.empty:

            st.info("No material records available.")

        else:

            labels = {
                f"{r['name']} | {r['city']} | {money(r['price'])}":
                int(r["id"])
                for _, r in df.iterrows()
            }

            selected = st.selectbox(
                "Choose a Material Record",
                list(labels.keys())
            )

            record_id = labels[selected]

            record = df[
                df["id"] == record_id
            ].iloc[0]

            current_price = (
                float(record["price"])
                if pd.notna(record["price"])
                and float(record["price"]) > 0
                else 1.0
            )

            with st.form("update_price_form"):

                new_price = st.number_input(
                    "Updated Price (₹)",
                    min_value=0.01,
                    value=current_price,
                    step=1.0
                )

                new_supplier = st.text_input(
                    "Supplier / Provider",
                    value=str(record["supplier"] or "")
                )

                new_source = st.text_input(
                    "Source / Quote Reference",
                    value="Admin-updated supplier quotation"
                )

                update = st.form_submit_button(
                    "UPDATE PRICE",
                    use_container_width=True
                )

            if update:

                if not new_supplier.strip():

                    st.error("Enter supplier name.")

                else:

                    try:

                        update_material_price(
                            record_id,
                            new_price,
                            new_supplier,
                            "Supplier quote",
                            new_source
                        )

                        st.success(
                            "Price updated and history recorded."
                        )

                        st.rerun()

                    except Exception as exc:
                        st.error(
                            f"Could not update price: {exc}"
                        )

    # ---------------- DELETE RECORD ----------------

    with tabs[3]:

        df = material_dataframe()

        if df.empty:

            st.info("No records available.")

        else:

            labels = {
                f"{r['name']} | {r['city']} | ID {int(r['id'])}":
                int(r["id"])
                for _, r in df.iterrows()
            }

            selected = st.selectbox(
                "Select Record to Delete",
                list(labels.keys())
            )

            confirm = st.checkbox(
                "I understand this also deletes the record's history."
            )

            if st.button(
                "DELETE SELECTED RECORD",
                disabled=not confirm
            ):

                delete_material(labels[selected])

                st.success("Record deleted.")

                st.rerun()

    # ---------------- USERS ----------------

    with tabs[4]:

        users = pd.DataFrame(get_users())

        if users.empty:

            st.info("No registered users yet.")

        else:

            st.dataframe(
                users,
                use_container_width=True,
                hide_index=True
            )


# ============================================================
# MAIN APPLICATION / NAVIGATION
# ============================================================

if "user" not in st.session_state:
    st.session_state.user = None


if st.session_state.user is None:

    login_page()

else:

    user = st.session_state.user

    role = user.get("role", "user")

    col1, col2 = st.columns([4, 1])

    with col1:

        st.markdown(
            f"**Welcome, {user['username']}** · "
            f"{'Administrator' if role == 'admin' else 'User'}"
        )

    with col2:

        if st.button(
            "LOG OUT",
            use_container_width=True
        ):

            st.session_state.user = None
            st.rerun()

    pages = [
        "Dashboard",
        "Material Tracker",
        "Price Comparison",
        "Cost Estimator",
        "Supplier Finder",
        "Price History",
        "3D Home Models",
    ]

    if role == "admin":
        pages.append("Admin Panel")

    selected_page = st.radio(
        "Main Navigation",
        pages,
        horizontal=True,
        label_visibility="collapsed"
    )

    st.markdown(
        "<hr style='border-color:#16466C'>",
        unsafe_allow_html=True
    )

    page_map = {
        "Dashboard": dashboard,
        "Material Tracker": material_tracker,
        "Price Comparison": price_comparison,
        "Cost Estimator": cost_estimator,
        "Supplier Finder": supplier_finder,
        "Price History": price_history_page,
        "3D Home Models": home_models,
        "Admin Panel": admin_panel,
    }

    page_map[selected_page]()
