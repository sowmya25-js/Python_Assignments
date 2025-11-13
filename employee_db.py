# employee_db.py
import sqlite3
import logging
from typing import Optional, Dict, Any, List, Tuple

# --- Logging configuration ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)


class EmployeeDB:
    """
    Small wrapper around an sqlite3 connection that:
      - Uses parameterized queries (prevents SQL injection)
      - Handles errors with try/except and logs operations
      - Implements context manager protocol so you can use `with`
      - Provides reusable CRUD methods
    """

    def __init__(self, db_path: str = "employee.db", timeout: float = 5.0):
        self.db_path = db_path
        self.timeout = timeout
        self.conn: Optional[sqlite3.Connection] = None
        self._connect()

    def _connect(self):
        try:
            self.conn = sqlite3.connect(self.db_path, timeout=self.timeout)
            # Row factory if you want dict-like access: self.conn.row_factory = sqlite3.Row
            logger.info("Database connected successfully: %s", self.db_path)
        except Exception as exc:
            logger.exception("Failed to connect to database: %s", exc)
            raise

    def close(self):
        if self.conn:
            try:
                self.conn.close()
                logger.info("Database connection closed.")
            except Exception:
                logger.exception("Error while closing the database connection.")
            finally:
                self.conn = None

    # Context manager support
    def __enter__(self):
        if not self.conn:
            self._connect()
        return self

    def __exit__(self, exc_type, exc, tb):
        # commit if no exception, otherwise rollback
        try:
            if exc_type is None:
                self.conn.commit()
                logger.debug("Transaction committed on exit.")
            else:
                self.conn.rollback()
                logger.warning("Transaction rolled back due to exception: %s", exc)
        except Exception:
            logger.exception("Error committing/rolling back on exit.")
        finally:
            self.close()

    # Utility method to get a cursor safely
    def _cursor(self):
        if not self.conn:
            raise RuntimeError("Database connection is not open.")
        return self.conn.cursor()

    # CRUD operations
    def create_employee_table(self):
        try:
            cur = self._cursor()
            cur.execute('''
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER,
                    department TEXT
                )
            ''')
            self.conn.commit()
            logger.info("Employee table created or already exists.")
        except Exception:
            logger.exception("Failed to create employee table.")
            raise

    def insert_employee(self, name: str, age: Optional[int], department: Optional[str]) -> int:
        try:
            cur = self._cursor()
            cur.execute(
                "INSERT INTO employees (name, age, department) VALUES (?, ?, ?)",
                (name, age, department)
            )
            self.conn.commit()
            rowid = cur.lastrowid
            logger.info("Inserted employee id=%s name=%s", rowid, name)
            return rowid
        except Exception:
            logger.exception("Failed to insert employee: %s", name)
            raise

    def fetch_employees(self) -> List[Tuple[Any, ...]]:
        try:
            cur = self._cursor()
            cur.execute("SELECT id, name, age, department FROM employees")
            rows = cur.fetchall()
            logger.info("Fetched %d employees.", len(rows))
            return rows
        except Exception:
            logger.exception("Failed to fetch employees.")
            raise

    def update_employee(self, emp_id: int, **fields) -> int:
        """
        Update named fields for the employee with id=emp_id.
        Example: update_employee(3, name="Alice", age=30)
        Returns number of rows updated.
        """
        if not fields:
            logger.warning("No fields provided to update for id=%s", emp_id)
            return 0

        # Build SET clause and parameters dynamically and safely
        set_clauses = []
        params = []
        for key, value in fields.items():
            if key not in ("name", "age", "department"):
                logger.warning("Ignoring unknown field: %s", key)
                continue
            set_clauses.append(f"{key} = ?")
            params.append(value)

        if not set_clauses:
            logger.warning("No valid fields to update for id=%s", emp_id)
            return 0

        params.append(emp_id)
        sql = f"UPDATE employees SET {', '.join(set_clauses)} WHERE id = ?"

        try:
            cur = self._cursor()
            cur.execute(sql, tuple(params))
            self.conn.commit()
            logger.info("Updated employee id=%s; fields=%s; rows=%s", emp_id, list(fields.keys()), cur.rowcount)
            return cur.rowcount
        except Exception:
            logger.exception("Failed to update employee id=%s", emp_id)
            raise

    def delete_employee(self, emp_id: int) -> int:
        try:
            cur = self._cursor()
            cur.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
            self.conn.commit()
            logger.info("Deleted employee id=%s; rows=%s", emp_id, cur.rowcount)
            return cur.rowcount
        except Exception:
            logger.exception("Failed to delete employee id=%s", emp_id)
            raise
