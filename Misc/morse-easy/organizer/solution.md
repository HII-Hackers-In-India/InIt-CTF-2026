# Beepy organizer solution

The audio contains International Morse code. Dots use one timing unit, dashes
use three units, and characters are separated by three silent units.

Use https://morsecode.world/international/decoder/audio-decoder-adaptive.html

Decoding `public/audio.wav` produces:

```text
B33PY_M0RS3_1S_C00L
```

Wrap the decoded message in the event flag format:

```text
InIt{B33PY_M0RS3_1S_C00L}
```

