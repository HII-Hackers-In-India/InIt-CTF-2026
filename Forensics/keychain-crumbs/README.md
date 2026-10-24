# keychain-crumbs

**Flag:** `InIt{k3ych4in_crumbs_l34k3d_0v3r_pl41n_http}`

| Field      | Value |
|------------|-------|
| Category   | forensics |
| Difficulty | Medium |
| Platforms  | Windows / Linux / macOS |

## Description
> Marcus Reid, a senior developer at **Halcyon Systems** — a studio that builds
> macOS and iOS software — installed a "cracked" copy of a paid productivity app
> from an unofficial mirror after his trial expired. Minutes later his MacBook
> began reaching out to an unfamiliar host posing as an Apple iCloud service. Our
> network sensor flagged the anomaly and captured full traffic before the
> workstation could be isolated.
>
> Triage confirmed an information-stealer had swept Marcus's home directory —
> browser credentials, his login Keychain, and system data — and shipped it to an
> attacker-controlled server. Stakeholders need to know exactly what left the
> network. Threat intel believes the operators were careless: they tunnelled
> everything over plaintext HTTP, and one stolen item appears to carry a secret the
> attacker meant to keep hidden.
>
> You have one artifact — the packet capture from the incident. Reconstruct what
> the stealer exfiltrated, profile the compromised host, and recover the secret the
> attackers accidentally leaked in the clear.

**Files given to players:** `dist/capture.pcap`

## Do I need a Mac? No.

No macOS device is required. Every artifact is a standard, cross-platform
format, and all the tooling needed to work through it runs the same on
Windows, Linux and macOS. The macOS knowledge is in *reading* the artifacts,
not in owning a Mac.

## Hints

1. Not everything leaving the host is the browser.
2. What was taken left in pieces, and not in order.

## What you'll learn

- What an information-stealer typically goes after on a victim's machine.
- How exfiltrated data is structured, and where sensitive material tends to live.
- How malicious traffic is disguised to blend in with normal activity.
- Reconstructing what was taken purely from captured evidence.

## Rebuild

```
cd challenge && python3 generate.py
```
Edit the `FLAG` value at the top of the generator to set your own flag.
