"""Build a database check without opening a connection."""
import crogent

print(crogent.db_row("shop", "orders", {"ref": "ORD-1041", "status": "confirmed"}))
