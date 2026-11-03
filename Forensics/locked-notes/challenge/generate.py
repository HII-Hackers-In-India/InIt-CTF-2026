#!/usr/bin/env python3
"""
Generator for the forensics challenge "locked-notes".

Builds a realistic snapshot of an Android app's private data directory
(/data/data/<package>/) for a fictional "Secure Notes" app, and packs it into
securenotes_data.tar.gz -- the single file handed to players.

All content is synthetic.

Intended solve:
  1. Extract the archive -> recognise the Android app-data layout.
  2. Open databases/notes.db with sqlite3.
  3. The note titled "Recovery Code" has a base64 body.
  4. base64-decode it -> the flag.
"""
import base64, gzip, os, shutil, sqlite3, tarfile, time

FLAG = "InIt{s3cur3_n0t3s_n0t_s0_s3cur3}"  # change freely
PKG = "com.larkfield.securenotes"
SEED_TS = 1744500000                              # fixed timestamps (deterministic)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "dist")
BUILD = os.path.join(HERE, "_build")


def build_tree(root):
    appdir = os.path.join(root, PKG)
    for sub in ("databases", "shared_prefs", "files", "cache", "code_cache"):
        os.makedirs(os.path.join(appdir, sub), exist_ok=True)

    # ---- databases/notes.db (SQLite) ----------------------------------------
    db = os.path.join(appdir, "databases", "notes.db")
    con = sqlite3.connect(db)
    con.execute("""CREATE TABLE notes(
        _id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT, body TEXT, is_locked INTEGER DEFAULT 0,
        created INTEGER, modified INTEGER)""")
    con.execute("""CREATE TABLE settings(key TEXT PRIMARY KEY, value TEXT)""")
    t = SEED_TS
    notes = [
        ("Shopping", "milk, eggs, coffee, phone charger", 0),
        ("Standup", "finish auth refactor, review PR #214, email vendor", 0),
        ("Wifi", "ssid: Larkfield-Guest  pass: welcome2larkfield", 0),
        # the target: body is base64 of the flag
        ("Recovery Code", gzip.compress(FLAG.encode()), 1),   # BLOB: strings-proof, forces DB open
        ("Gym", "locker 42, combo 11-24-07", 0),
    ]
    for i, (title, body, lock) in enumerate(notes):
        con.execute("INSERT INTO notes(title,body,is_locked,created,modified) VALUES(?,?,?,?,?)",
                    (title, body, lock, t + i * 3600, t + i * 3600 + 120))
    con.executemany("INSERT INTO settings(key,value) VALUES(?,?)", [
        ("schema_version", "3"),
        ("biometric_unlock", "true"),
        ("app_pin_set", "true"),
        ("last_opened_note", "4"),
    ])
    con.commit(); con.close()

    # ---- shared_prefs xml (typical Android prefs, with a decoy token) --------
    decoy = base64.b64encode(b"larkfield-session-not-the-flag").decode()
    prefs = f'''<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <boolean name="first_run" value="false" />
    <boolean name="biometric_unlock" value="true" />
    <int name="failed_unlock_attempts" value="0" />
    <long name="last_backup_ts" value="{(SEED_TS)*1000}" />
    <string name="device_id">a1b2c3d4e5f60718</string>
    <string name="last_backup_token">{decoy}</string>
    <string name="theme">dark</string>
</map>
'''
    with open(os.path.join(appdir, "shared_prefs", f"{PKG}_preferences.xml"), "w") as f:
        f.write(prefs)

    # ---- files/ and cache noise ---------------------------------------------
    with open(os.path.join(appdir, "files", "onboarding_seen"), "w") as f:
        f.write("1")
    with open(os.path.join(appdir, "cache", "image_cache.tmp"), "wb") as f:
        f.write(os.urandom(256))

    # ---- a logcat snippet at the top level (background noise) ----------------
    logcat = (
        "10-11 09:14:02.113  1123  1123 I SecureNotes: app start, schema=3\n"
        "10-11 09:14:02.550  1123  1188 D SecureNotes: biometric prompt shown\n"
        "10-11 09:14:05.880  1123  1123 I SecureNotes: unlock success uid=10217\n"
        "10-11 09:14:11.200  1123  1188 D SecureNotes: opened note _id=4 (locked)\n"
        "10-11 09:15:40.010  1123  1123 I SecureNotes: autosave notes.db\n"
    )
    with open(os.path.join(root, "logcat.txt"), "w") as f:
        f.write(logcat)


def main():
    if os.path.exists(BUILD):
        shutil.rmtree(BUILD)
    os.makedirs(BUILD)
    os.makedirs(OUT, exist_ok=True)
    build_tree(BUILD)

    out = os.path.join(OUT, "securenotes_data.tar.gz")
    # deterministic tar: sorted names, fixed mtime
    with tarfile.open(out, "w:gz") as tar:
        for dirpath, dirs, files in os.walk(BUILD):
            dirs.sort(); files.sort()
            for name in files:
                full = os.path.join(dirpath, name)
                arc = os.path.relpath(full, BUILD)
                ti = tar.gettarinfo(full, arcname=arc)
                ti.mtime = SEED_TS; ti.uid = ti.gid = 0
                ti.uname = ti.gname = ""
                with open(full, "rb") as fh:
                    tar.addfile(ti, fh)
    shutil.rmtree(BUILD)
    print(f"[+] wrote {out}")
    print(f"[+] flag = {FLAG}")


if __name__ == "__main__":
    main()
