# ec2-dropper

**Flag:** `InIt{imds_k3y3d_s3cr3t_v4ult}`

| Field      | Value |
|------------|-------|
| Category   | forensics (malware code review / cloud) |
| Difficulty | Medium |
| Platforms  | Windows / Linux / macOS |

> **Scope note:** the reviewed script is an **inert, benign sample**. It only
> derives a key and decrypts a local config file — there is no working theft,
> exfiltration, persistence, or destructive behaviour. The attack context lives in
> the incident narrative and the (text) host logs, not in functioning malicious code.

## Description

> An EC2 instance in our web tier was found running an unauthorised scheduled
> script, `/opt/agent/vault.py`, installed right after an SSH login from an
> address nobody recognised. The script keeps its configuration in an encrypted
> vault — and the key isn't stored on disk. It's derived at runtime from the
> instance's own identity.
>
> We pulled the script, the vault, and the host logs. Review the code, work out
> how the vault is keyed, and recover the operator's configuration note.

**Files given to players:** `dist/incident_ec2.zip`
```
incident_ec2/
├── INCIDENT.txt
├── agent/vault.py          <- review this
├── agent/vault.bin         <- the encrypted config vault
└── artifacts/
    ├── cloud-init-output.log
    ├── crontab.txt
    └── syslog.txt
```

## What you'll learn

- Reading unfamiliar code to work out what it does — without running it.
- How a secret can be tied to the identity of the machine it ran on (environment keying).
- Applied basics: reconstructing a key and decrypting protected data.
- Where a cloud instance records information about itself.

## Hints

1. Read the code — don't run it.
2. The key to the vault isn't stored in the files. It's tied to the machine the code ran on.

## Rebuild

```
cd challenge && python3 generate.py
```
Edit the `FLAG` value at the top of the generator to set your own flag.
