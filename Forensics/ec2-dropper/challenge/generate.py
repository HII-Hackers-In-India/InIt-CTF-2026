#!/usr/bin/env python3
"""
Generator for the code-review challenge "ec2-dropper".

Builds an INERT, fully benign sample for defensive analysis practice. The script
players review (agent/vault.py) is an ordinary, readable Python utility: it
derives an AES key from the EC2 instance-id and decrypts a local config file. It
performs NO network theft, exfiltration, persistence, or destructive action --
those are only described in the incident narrative and the (text) host logs.

The exercise is code review + cloud-metadata reasoning:
  1. Read agent/vault.py and see the key = sha256("s4lt_" + <instance-id>).
  2. The script can't fetch IMDS off-box, so recover the instance-id from the
     collected host artifacts (artifacts/cloud-init-output.log).
  3. Rebuild the key, AES-CBC-decrypt agent/vault.bin -> config JSON -> the flag.

Output: dist/incident_ec2.zip
"""
import hashlib, json, os, shutil, zipfile
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

FLAG = "InIt{imds_k3y3d_s3cr3t_v4ult}"              # change freely
INSTANCE_ID = "i-0a1b2c3d4e5f67890"
REGION = "ap-south-1"
AMI = "ami-0f3c9e4b21d7a5c88"
SALT = "s4lt_"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "dist"); os.makedirs(OUT, exist_ok=True)
BUILD = os.path.join(HERE, "_b")

# ---- the decrypted config (holds the flag) ---------------------------------
CONFIG = {
    "config_version": 2,
    "collected_region": REGION,
    "operator_note": FLAG,
}

# ---- the script players review (benign crypto/config helper) ---------------
VAULT_PY = '''#!/usr/bin/env python3
# Found under /opt/agent/ during IR on the instance. Reviewed as evidence.
# Decrypts its local config vault using a key tied to the EC2 instance identity.
import hashlib, json, sys
from pathlib import Path
from Crypto.Cipher import AES

SALT = "s4lt_"

def instance_id() -> str:
    # On the live host this read the instance metadata service (IMDS).
    # Offline, it would use a cached id -- but that cache is not present here.
    cache = Path(__file__).with_name("instance-id.cache")
    if cache.exists():
        return cache.read_text().strip()
    import urllib.request
    url = "http://169.254.169.254/latest/meta-data/instance-id"
    return urllib.request.urlopen(url, timeout=1).read().decode()

def derive_key(iid: str) -> bytes:
    # 256-bit key = SHA-256 of the salt concatenated with the instance-id.
    return hashlib.sha256((SALT + iid).encode()).digest()

def open_vault(path: str) -> dict:
    blob = Path(path).read_bytes()
    iv, ciphertext = blob[:16], blob[16:]          # IV is prepended
    key = derive_key(instance_id())
    plain = AES.new(key, AES.MODE_CBC, iv).decrypt(ciphertext)
    plain = plain[:-plain[-1]]                      # strip PKCS#7 padding
    return json.loads(plain)

if __name__ == "__main__":
    vault = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).with_name("vault.bin"))
    print(json.dumps(open_vault(vault), indent=2))
'''

CLOUD_INIT = f'''Cloud-init v. 23.1.2 running 'modules:final'
ci-info: no authorized SSH keys fingerprints found for user ubuntu.
ec2: -----BEGIN SSH HOST KEY FINGERPRINTS-----
ec2: 256 SHA256:3b1f...redacted (ED25519)
ec2: -----END SSH HOST KEY FINGERPRINTS-----
[  OK  ] Cloud-init target reached.
instance-id: {INSTANCE_ID}
instance-type: t3.small
region: {REGION}
ami-id: {AMI}
local-hostname: ip-10-0-3-47.ap-south-1.compute.internal
Cloud-init v. 23.1.2 finished at Mon, 13 Oct 2026 02:19:41 +0000
'''

CRONTAB = '''# /var/spool/cron/crontabs/ubuntu  (collected during IR)
*/5 * * * * /usr/bin/python3 /opt/agent/vault.py >/dev/null 2>&1
'''

SYSLOG = f'''Oct 13 02:14:07 ip-10-0-3-47 sshd[2211]: Accepted publickey for ubuntu from 203.0.113.44 port 51022
Oct 13 02:15:51 ip-10-0-3-47 sudo:   ubuntu : TTY=pts/0 ; PWD=/home/ubuntu ; USER=root ; COMMAND=/bin/mkdir -p /opt/agent
Oct 13 02:16:03 ip-10-0-3-47 python3[2290]: agent: loaded config vault (version 2)
Oct 13 02:16:03 ip-10-0-3-47 CRON[2301]: (ubuntu) CMD (/usr/bin/python3 /opt/agent/vault.py)
'''

INCIDENT = '''INCIDENT NOTE — CERT
---------------------
An EC2 instance (web tier) was found running an unauthorised scheduled script,
/opt/agent/vault.py, installed after an SSH login from an unfamiliar address.
The script keeps its configuration in an encrypted vault (vault.bin) and the key
is NOT stored on disk — it is derived at runtime from the instance's own
identity. We pulled the script, the vault, and the host logs below.

Your task: review the script, work out how the vault is keyed, and recover the
operator's configuration note from vault.bin.
'''


def main():
    if os.path.exists(BUILD):
        shutil.rmtree(BUILD)
    base = os.path.join(BUILD, "incident_ec2")
    os.makedirs(os.path.join(base, "agent"))
    os.makedirs(os.path.join(base, "artifacts"))

    # encrypt the config vault with the IMDS-derived key
    key = hashlib.sha256((SALT + INSTANCE_ID).encode()).digest()
    iv = bytes.fromhex("00112233445566778899aabbccddeeff")
    ct = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(json.dumps(CONFIG).encode(), 16))
    with open(os.path.join(base, "agent", "vault.bin"), "wb") as f:
        f.write(iv + ct)
    with open(os.path.join(base, "agent", "vault.py"), "w") as f:
        f.write(VAULT_PY)
    with open(os.path.join(base, "artifacts", "cloud-init-output.log"), "w") as f:
        f.write(CLOUD_INIT)
    with open(os.path.join(base, "artifacts", "crontab.txt"), "w") as f:
        f.write(CRONTAB)
    with open(os.path.join(base, "artifacts", "syslog.txt"), "w") as f:
        f.write(SYSLOG)
    with open(os.path.join(base, "INCIDENT.txt"), "w") as f:
        f.write(INCIDENT)

    out = os.path.join(OUT, "incident_ec2.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for dp, _, files in os.walk(base):
            for name in sorted(files):
                full = os.path.join(dp, name)
                z.write(full, os.path.relpath(full, BUILD))
    shutil.rmtree(BUILD)
    print(f"[+] wrote {out}")
    print(f"[+] flag = {FLAG}")


if __name__ == "__main__":
    main()
