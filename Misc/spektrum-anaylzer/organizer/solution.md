# Organizer solution

The WAV encodes a bitmap of the flag as tones. Time is the horizontal axis,
frequency is the vertical axis, and each active bitmap pixel becomes a short
sine wave at the matching frequency.

## Intended solve path

1. Open [dCode's Spectral Analysis tool](https://www.dcode.fr/spectral-analysis).
2. Select `audio.wav`.
3. Leave **Logarithmic scale** checked and **Scroll Speed** at its default `1`.
4. Press play and watch the canvas. The one-line message appears near the end
   of the short recording:

   `InIt{W0ah_Y0u_S33_M3!}`

If the browser keeps scrolling after playback, replay the file and pause it as
soon as the final brace appears. 

## Regeneration

From this organizer directory, run:

```powershell
node .\generate.js
```
