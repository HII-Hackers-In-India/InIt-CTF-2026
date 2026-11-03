# deleted-evidence

**Flag:** `InIt{d3l3t3d_but_n0t_g0n3}`

| Field      | Value |
|------------|-------|
| Category   | forensics (Windows / disk & filesystem) |
| Difficulty | Easy |
| Analysis   | Windows / Linux / macOS |

## Description

> It started at 02:14 on a Sunday. Tanvoro Systems' monitoring lit up red —
> gigabytes of source code and unreleased product designs pouring out of a
> developer's workstation to an address nobody recognised. By the time the on-call
> analyst reached the floor and ripped out the network cable, the intruder had been
> inside for hours — and had spent the last of them calmly deleting files, trying
> to erase every trace of what they'd touched.
>
> We seized the drive before it could be wiped and imaged it. The suspect is
> certain the evidence is gone for good. But on a filesystem, **Delete** doesn't
> mean *erased* — it just means *forgotten*.
>
> Find what they tried to bury.

**Files given to players:** `dist/evidence.img`

## What you'll learn

- How raw disk images are laid out (partitions, filesystems) and how to navigate them with forensic tooling.
- Why "deleting" a file doesn't remove its data from the disk — and how to get it back.
- Spotting when recovered data has been lightly disguised, and undoing it.

## Hints

1. Gone from the file listing isn't the same as gone from the disk.
2. When you turn up a value that looks out of place, it won't read cleanly at first.

## Rebuild

```
cd challenge && sudo ./generate.sh
```
Edit the `FLAG` value at the top of the generator to set your own flag.
