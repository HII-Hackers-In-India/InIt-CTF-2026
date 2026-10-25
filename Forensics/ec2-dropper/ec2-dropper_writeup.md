# ec2-dropper — writeup

1. Review `agent/vault.py`: the key is `sha256("s4lt_" + <instance-id>)`, and
   `vault.bin` is `IV(16 bytes) + AES-CBC(ciphertext)`.
2. Get the instance-id from `artifacts/cloud-init-output.log`
   (`instance-id: i-0a1b2c3d4e5f67890`).
3. Rebuild the key and decrypt `vault.bin` → config JSON; `operator_note` is the flag.

```python
import hashlib, json
from Crypto.Cipher import AES
key = hashlib.sha256(b"s4lt_i-0a1b2c3d4e5f67890").digest()
blob = open("agent/vault.bin","rb").read()
pt = AES.new(key, AES.MODE_CBC, blob[:16]).decrypt(blob[16:])
print(json.loads(pt[:-pt[-1]])["operator_note"])
```

**Flag:** `InIt{imds_k3y3d_s3cr3t_v4ult}`
