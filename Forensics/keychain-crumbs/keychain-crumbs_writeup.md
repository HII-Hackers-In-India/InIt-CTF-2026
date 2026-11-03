# keychain-crumbs — writeup

1. Open `capture.pcap` and filter `http.request`. Among normal browsing there are
   **58 `POST /api/collect`** to `update.icloud-sync.cc`. Each body is
   `{"id": N, "part": "<base64>"}`.
2. Collect every `part`, **sort by `id`** (wire order is shuffled), concatenate,
   and base64-decode once → a ZIP.
3. Extract the ZIP. In `Library/Keychains/keychain_dump.txt`, the `genp` item
   labelled **`backup-key`** has a base64 `data:` value.
4. Base64-decode that value → the flag.

```bash
tshark -r capture.pcap -Y 'http.request.method=="POST"' -T fields \
  -e json.value.number -e json.value.string \
  | sort -n | awk '{printf "%s",$2}' | base64 -d > haul.zip
unzip -o haul.zip
# decode the backup-key data: field
```

**Flag:** `InIt{k3ych4in_crumbs_l34k3d_0v3r_pl41n_http}`
