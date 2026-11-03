# locked-notes — writeup

1. Extract: `tar xzf securenotes_data.tar.gz`.
2. Open `com.larkfield.securenotes/databases/notes.db` (SQLite). The note titled
   **`Recovery Code`** stores a binary **BLOB** (a gzip stream) in its `body`.
3. Read that BLOB and `gunzip` it → the flag.

```python
import sqlite3, gzip
db = "com.larkfield.securenotes/databases/notes.db"
b = sqlite3.connect(db).execute(
    "select body from notes where title='Recovery Code'").fetchone()[0]
print(gzip.decompress(b).decode())
```

**Flag:** `InIt{s3cur3_n0t3s_n0t_s0_s3cur3}`
