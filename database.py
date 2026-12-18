import sqlite3
from pathlib import Path
from datetime import datetime, timezone, timedelta

# Store the database inside the ShopEaseAI project folder
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "shopease.db"


def get_connection():
    """Open a connection to the SQLite database."""
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def get_timestamp():
    """Return the current UTC timestamp."""
    return datetime.now(timezone.utc).isoformat()


def init_db():
    """Create the required database tables."""
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                latency_ms INTEGER,
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id)
                    REFERENCES sessions(session_id)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id INTEGER NOT NULL,
                rating INTEGER NOT NULL CHECK(rating IN (-1, 1)),
                created_at TEXT NOT NULL,
                FOREIGN KEY (message_id)
                    REFERENCES messages(message_id)
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_messages_session
            ON messages(session_id, message_id)
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1
                    CHECK (quantity > 0),
                total_amount REAL NOT NULL
                    CHECK (total_amount >= 0),
                status TEXT NOT NULL CHECK (
                    status IN (
                        'Processing',
                        'Shipped',
                        'In Transit',
                        'Delivered',
                        'Cancelled'
                    )
                ),
                order_date TEXT NOT NULL,
                estimated_delivery TEXT,
                tracking_status TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS return_requests (
                return_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id TEXT NOT NULL,
                reason TEXT NOT NULL,
                return_status TEXT NOT NULL DEFAULT 'Requested'
                    CHECK (
                        return_status IN (
                            'Requested',
                            'Approved',
                            'Rejected',
                            'Completed'
                        )
                    ),
                refund_status TEXT NOT NULL DEFAULT 'Not started'
                    CHECK (
                        refund_status IN (
                            'Not started',
                            'Pending',
                            'Processed'
                        )
                    ),
                created_at TEXT NOT NULL,
                FOREIGN KEY (order_id)
                    REFERENCES orders(order_id)
            )
        """)

        


def create_session(session_id):
    """Register a new chat session if it does not exist."""
    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO sessions (session_id, created_at)
            VALUES (?, ?)
            """,
            (session_id, get_timestamp())
        )


def log_message(session_id, role, content, latency_ms=None):
    """Save a chat message and return its database ID."""

    if role not in ("user", "assistant"):
        raise ValueError("Role must be 'user' or 'assistant'.")

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO messages
                (session_id, role, content, latency_ms, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                session_id,
                role,
                content,
                latency_ms,
                get_timestamp()
            )
        )

        return cursor.lastrowid


def get_messages(session_id):
    """Retrieve the messages belonging to a chat session."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT role, content, latency_ms, created_at
            FROM messages
            WHERE session_id = ?
            ORDER BY message_id
            """,
            (session_id,)
        ).fetchall()

    return rows

def save_feedback(message_id, rating):
    """Save customer feedback for an assistant message."""

    if rating not in (-1, 1):
        raise ValueError("Rating must be -1 or 1.")

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO feedback
                (message_id, rating, created_at)
            VALUES (?, ?, ?)
            """,
            (message_id, rating, get_timestamp())
        )

def seed_sample_orders():
    """Insert fictional demonstration orders if they do not exist."""

    today = datetime.now(timezone.utc).date()

    orders = [
        (
            "SE1001",
            "SE101",
            "SoundWave Lite Headphones",
            1,
            1499.00,
            "Processing",
            (today - timedelta(days=1)).isoformat(),
            (today + timedelta(days=5)).isoformat(),
            "Order confirmed; awaiting dispatch (demo record)"
        ),
        (
            "SE1002",
            "SE102",
            "ClickPro Wireless Mouse",
            1,
            699.00,
            "In Transit",
            (today - timedelta(days=3)).isoformat(),
            (today + timedelta(days=2)).isoformat(),
            "Parcel moving through the courier network (demo record)"
        ),
        (
            "SE1003",
            "SE104",
            "FlexStand Laptop Stand",
            1,
            999.00,
            "Delivered",
            (today - timedelta(days=7)).isoformat(),
            (today - timedelta(days=3)).isoformat(),
            "Delivered successfully (demo record)"
        ),
        (
            "SE1004",
            "SE105",
            "ConnectPlus USB-C Hub",
            1,
            1799.00,
            "Shipped",
            (today - timedelta(days=2)).isoformat(),
            (today + timedelta(days=3)).isoformat(),
            "Dispatched and awaiting further courier updates (demo record)"
        ),
        (
            "SE1005",
            "SE103",
            "KeyType Mechanical Keyboard",
            1,
            2499.00,
            "Delivered",
            (today - timedelta(days=15)).isoformat(),
            (today - timedelta(days=9)).isoformat(),
            "Delivered successfully (demo record)"
        ),
        (
            "SE1006",
            "SE101",
            "SoundWave Lite Headphones",
            1,
            1499.00,
            "Delivered",
            (today - timedelta(days=3)).isoformat(),
            (today - timedelta(days=1)).isoformat(),
            "Delivered successfully (demo record)"
        ),
        (
            "SE1007",
            "SE104",
            "FlexStand Laptop Stand",
            1,
            999.00,
            "Delivered",
            (today - timedelta(days=2)).isoformat(),
            (today - timedelta(days=1)).isoformat(),
            "Delivered successfully (demo record)"
        ),
    ]

    with get_connection() as connection:
        connection.executemany(
            """
            INSERT OR IGNORE INTO orders (
                order_id,
                product_id,
                product_name,
                quantity,
                total_amount,
                status,
                order_date,
                estimated_delivery,
                tracking_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            orders
        )

def get_order(order_id):
    """Retrieve a sample order by its order ID."""

    if not order_id:
        return None

    order_id = order_id.strip().upper()

    with get_connection() as connection:
        connection.row_factory = sqlite3.Row

        row = connection.execute(
            """
            SELECT
                order_id,
                product_id,
                product_name,
                quantity,
                total_amount,
                status,
                order_date,
                estimated_delivery,
                tracking_status
            FROM orders
            WHERE order_id = ?
            """,
            (order_id,)
        ).fetchone()

    return dict(row) if row else None


def cancel_order(order_id):
    """Cancel a demo order only if it is still processing."""

    if not order_id or not order_id.strip():
        return {
            "success": False,
            "message": "Please enter an order ID."
        }

    order_id = order_id.strip().upper()

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT order_id, status
            FROM orders
            WHERE order_id = ?
            """,
            (order_id,)
        ).fetchone()

        if row is None:
            return {
                "success": False,
                "message": f"Order {order_id} was not found."
            }

        current_status = row[1]

        # Cancellation is permitted only before dispatch.
        if current_status != "Processing":
            return {
                "success": False,
                "message": (
                    f"Order {order_id} cannot be cancelled "
                    f"because its current status is "
                    f"'{current_status}'. In this demo, only "
                    "Processing orders can be cancelled."
                )
            }

        cursor = connection.execute(
            """
            UPDATE orders
            SET status = 'Cancelled',
                tracking_status = ?
            WHERE order_id = ?
              AND status = 'Processing'
            """,
            (
                "Cancellation completed before dispatch "
                "(demo record)",
                order_id
            )
        )

        if cursor.rowcount != 1:
            return {
                "success": False,
                "message": (
                    "The order status changed before cancellation "
                    "could be completed. Please check the order again."
                )
            }

        return {
            "success": True,
            "message": (
                f"Demo order {order_id} has been cancelled "
                "successfully."
            )
        }


def request_return(order_id, reason):
    """Create a return request if a demo order is eligible."""

    if not order_id or not order_id.strip():
        return {
            "success": False,
            "message": "Please enter an order ID."
        }

    if not reason or not reason.strip():
        return {
            "success": False,
            "message": "Please select a reason for the return."
        }

    order_id = order_id.strip().upper()
    reason = reason.strip()

    allowed_reasons = {
        "Damaged product",
        "Defective product",
        "Wrong product delivered",
        "Change of mind"
    }

    if reason not in allowed_reasons:
        return {
            "success": False,
            "message": "Please select a valid return reason."
        }

    with get_connection() as connection:
        order = connection.execute(
            """
            SELECT order_id, status, estimated_delivery
            FROM orders
            WHERE order_id = ?
            """,
            (order_id,)
        ).fetchone()

        if order is None:
            return {
                "success": False,
                "message": f"Order {order_id} was not found."
            }

        order_status = order[1]
        delivery_date_text = order[2]

        if order_status != "Delivered":
            return {
                "success": False,
                "message": (
                    "A return can be requested only for a "
                    "delivered demo order."
                )
            }

        # For these fictional delivered orders, use the stored
        # delivery date as the reference date for return eligibility.
        try:
            delivery_date = datetime.fromisoformat(
                delivery_date_text
            ).date()
        except (TypeError, ValueError):
            return {
                "success": False,
                "message": "The demo delivery date is unavailable."
            }

        today = datetime.now(timezone.utc).date()
        days_since_delivery = (today - delivery_date).days

        if days_since_delivery < 0 or days_since_delivery > 7:
            return {
                "success": False,
                "message": (
                    "This order is outside the 7-calendar-day "
                    "demo return window."
                )
            }

        existing_request = connection.execute(
            """
            SELECT return_id
            FROM return_requests
            WHERE order_id = ?
              AND return_status IN ('Requested', 'Approved')
            LIMIT 1
            """,
            (order_id,)
        ).fetchone()

        if existing_request:
            return {
                "success": False,
                "message": (
                    "An active return request already exists "
                    "for this order."
                )
            }

        cursor = connection.execute(
            """
            INSERT INTO return_requests (
                order_id,
                reason,
                return_status,
                refund_status,
                created_at
            )
            VALUES (?, ?, 'Requested', 'Not started', ?)
            """,
            (order_id, reason, get_timestamp())
        )

        return_id = cursor.lastrowid

    return {
        "success": True,
        "return_id": return_id,
        "message": (
            f"Demo return request R{ return_id:04d} "
            f"has been submitted for order {order_id}. "
            "Its status is Requested; no refund has been processed."
        )
    }

def get_return_status(order_id):
    """Get the latest return and refund status for a demo order."""

    if not order_id or not order_id.strip():
        return None

    order_id = order_id.strip().upper()

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                return_id,
                order_id,
                reason,
                return_status,
                refund_status,
                created_at
            FROM return_requests
            WHERE order_id = ?
            ORDER BY return_id DESC
            LIMIT 1
            """,
            (order_id,)
        ).fetchone()

    if row is None:
        return None

    return {
        "return_id": row[0],
        "order_id": row[1],
        "reason": row[2],
        "return_status": row[3],
        "refund_status": row[4],
        "created_at": row[5]
    }