# deleted-evidence — writeup

1. Find the partition: `mmls evidence.img` → one **NTFS** partition at sector **2048**.
2. List files incl. deleted: `fls -o 2048 -rp evidence.img` → a deleted entry
   `Users/j.morris/Documents/recovery_code.gz` (marked `*`); note its inode.
3. Recover it, `gunzip`, then ROT13-decode:

```bash
icat -o 2048 evidence.img <inode> | gunzip | tr 'A-Za-z' 'N-ZA-Mn-za-m'
```

**Flag:** `InIt{d3l3t3d_but_n0t_g0n3}`
