# locked-notes

**Flag:** `InIt{s3cur3_n0t3s_n0t_s0_s3cur3}`

| Field      | Value |
|------------|-------|
| Category   | forensics (Android) |
| Difficulty | Easy |
| Platforms  | Windows / Linux / macOS |

## Description

> We pulled the app data from a suspect's Android phone during an investigation.
> The "Secure Notes" app looked locked on the device, but the data folder came off
> cleanly. We think they stashed something in there.
>
> Recover the hidden note.

**Files given to players:** `dist/securenotes_data.tar.gz`

## What you'll learn

- The structure of mobile app data and where applications keep their state.
- Reading an application's stored data to pull out records.
- Recognising and decoding lightly encoded values.

## Hints

1. A familiar app-data layout — the interesting data usually sits in a database.
2. One entry doesn't read like the others.

## Rebuild

```
cd challenge && python3 generate.py
```
Edit the `FLAG` value at the top of the generator to set your own flag.
