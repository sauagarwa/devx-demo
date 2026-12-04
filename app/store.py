"""In-memory storage for kudos.

The app runs as a single replica with a single worker, so a list guarded by
a lock is enough for the demo. Data is lost on restart, which is fine here.
"""
import threading
from datetime import datetime, timezone


class KudosStore:
    def __init__(self):
        self._lock = threading.Lock()
        self._items = []
        self._next_id = 1

    def all(self):
        """Return every kudos, newest first."""
        with self._lock:
            return [dict(item) for item in reversed(self._items)]

    def add(self, to, sender, message):
        """Store a new kudos and return a copy of it."""
        with self._lock:
            item = {
                "id": self._next_id,
                "to": to,
                "from": sender,
                "message": message,
                "votes": 0,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            self._next_id += 1
            self._items.append(item)
            return dict(item)
