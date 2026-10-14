"use strict";

const fs = require("fs");
const path = require("path");
const zlib = require("zlib");
const crypto = require("crypto");

const FLAG = "InIt{W0ah_Y0u_S33_M3!}";
const FLAG_LINES = [FLAG];
const SAMPLE_RATE = 48_000;
const FFT_SIZE = 2_048;
const DCODE_WIDTH = 420;
const DCODE_HEIGHT = 300;
const DCODE_SCROLL_SPEED = 1;
const DISPLAY_BAND_RADIUS = 4;
const COLUMN_SECONDS = 0.050;
const LEAD_SECONDS = 0.20;
const TAIL_SECONDS = 0.28;
const TONE_AMPLITUDE = 0.040;
const FADE_SECONDS = 0.008;

const FONT = {
  "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
  "n": ["00000", "00000", "11110", "10001", "10001", "10001", "10001"],
  "t": ["00100", "00100", "11111", "00100", "00100", "00101", "00010"],
  "{": ["00110", "00100", "00100", "11000", "00100", "00100", "00110"],
  "}": ["01100", "00100", "00100", "00011", "00100", "00100", "01100"],
  "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
  "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
  "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
  "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
  "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
  "h": ["10000", "10000", "10110", "11001", "10001", "10001", "10001"],
  "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
  "r": ["00000", "00000", "10110", "11001", "10000", "10000", "10000"],
  "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
  "4": ["10010", "10010", "10010", "11111", "00010", "00010", "00010"],
  "a": ["00000", "00000", "01110", "00001", "01111", "10001", "01111"],
  "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
  "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
  "p": ["00000", "11110", "10001", "11110", "10000", "10000", "10000"],
  "c": ["00000", "00000", "01111", "10000", "10000", "10000", "01111"],
  "l": ["11000", "01000", "01000", "01000", "01000", "01001", "00110"],
  "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
  "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
  "y": ["00000", "10001", "10001", "01111", "00001", "00010", "11100"],
  "s": ["00000", "00000", "01111", "10000", "01110", "00001", "11110"],
  "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
  "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
  "f": ["00110", "01000", "11100", "01000", "01000", "01000", "01000"],
  "u": ["00000", "00000", "10001", "10001", "10001", "10011", "01101"],
};

function dcodeLogScale(displayIndex, total = FFT_SIZE / 2) {
  const logMax = Math.log2(total + 1);
  return Math.round(2 ** (logMax * displayIndex / total) - 1);
}

const DISPLAY_INDICES_TOP_TO_BOTTOM = [
  900, 870, 840, 810, 780, 750, 720,
  650, 620, 590, 560, 530, 500, 470,
];
const ROW_FREQUENCIES = DISPLAY_INDICES_TOP_TO_BOTTOM.map((centerIndex) => {
  const bins = new Set();
  for (let displayIndex = centerIndex - DISPLAY_BAND_RADIUS;
    displayIndex <= centerIndex + DISPLAY_BAND_RADIUS;
    displayIndex += 1) {
    bins.add(dcodeLogScale(displayIndex));
  }
  return [...bins].map((bin) => bin * SAMPLE_RATE / FFT_SIZE);
});

function buildLineGrid(text) {
  const rows = Array.from({ length: 7 }, () => []);
  for (const character of text) {
    const glyph = FONT[character];
    if (!glyph) throw new Error(`No bitmap glyph for ${JSON.stringify(character)}`);
    for (let row = 0; row < 7; row += 1) {
      for (const pixel of glyph[row]) rows[row].push(pixel === "1");
      rows[row].push(false);
    }
  }
  for (const row of rows) row.pop();
  return rows;
}

function buildTextGrid(lines) {
  const lineGrids = lines.map(buildLineGrid);
  const width = Math.max(...lineGrids.map((grid) => grid[0].length));
  return lineGrids.flatMap((grid) => grid.map((row) => [
    ...row,
    ...Array(width - row.length).fill(false),
  ]));
}

function raisedCosine(position) {
  return 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, position)));
}

function pixelEnvelope(grid, row, column, offset, samplesPerColumn, fadeSamples) {
  if (!grid[row][column]) return 0;
  const previousIsOn = column > 0 && grid[row][column - 1];
  const nextIsOn = column + 1 < grid[row].length && grid[row][column + 1];
  let envelope = 1;
  if (!previousIsOn && offset < fadeSamples) envelope *= raisedCosine(offset / fadeSamples);
  if (!nextIsOn && offset >= samplesPerColumn - fadeSamples) {
    envelope *= raisedCosine((samplesPerColumn - 1 - offset) / fadeSamples);
  }
  return envelope;
}

function synthesize(grid) {
  const samplesPerColumn = Math.round(COLUMN_SECONDS * SAMPLE_RATE);
  const fadeSamples = Math.round(FADE_SECONDS * SAMPLE_RATE);
  const leadSamples = Math.round(LEAD_SECONDS * SAMPLE_RATE);
  const tailSamples = Math.round(TAIL_SECONDS * SAMPLE_RATE);
  const bodySamples = grid[0].length * samplesPerColumn;
  const samples = new Float64Array(leadSamples + bodySamples + tailSamples);
  const phases = ROW_FREQUENCIES.map((frequencies, row) => frequencies.map(
    (_, component) => (row * 0.731 + component * 1.173) % (2 * Math.PI),
  ));

  for (let bodyIndex = 0; bodyIndex < bodySamples; bodyIndex += 1) {
    const column = Math.floor(bodyIndex / samplesPerColumn);
    const offset = bodyIndex % samplesPerColumn;
    let value = 0;
    for (let row = 0; row < grid.length; row += 1) {
      const envelope = pixelEnvelope(grid, row, column, offset, samplesPerColumn, fadeSamples);
      const frequencies = ROW_FREQUENCIES[row];
      const componentAmplitude = TONE_AMPLITUDE / Math.sqrt(frequencies.length);
      for (let component = 0; component < frequencies.length; component += 1) {
        if (envelope !== 0) {
          value += componentAmplitude * envelope * Math.sin(phases[row][component]);
        }
        phases[row][component] += 2 * Math.PI * frequencies[component] / SAMPLE_RATE;
        if (phases[row][component] >= 2 * Math.PI) phases[row][component] -= 2 * Math.PI;
      }
    }
    samples[leadSamples + bodyIndex] = value;
  }

  let peak = 0;
  for (const sample of samples) peak = Math.max(peak, Math.abs(sample));
  if (peak > 0.92) {
    const scale = 0.92 / peak;
    for (let i = 0; i < samples.length; i += 1) samples[i] *= scale;
  }
  return samples;
}

function wavBuffer(samples) {
  const dataLength = samples.length * 2;
  const buffer = Buffer.alloc(44 + dataLength);
  buffer.write("RIFF", 0, "ascii");
  buffer.writeUInt32LE(36 + dataLength, 4);
  buffer.write("WAVE", 8, "ascii");
  buffer.write("fmt ", 12, "ascii");
  buffer.writeUInt32LE(16, 16);
  buffer.writeUInt16LE(1, 20);
  buffer.writeUInt16LE(1, 22);
  buffer.writeUInt32LE(SAMPLE_RATE, 24);
  buffer.writeUInt32LE(SAMPLE_RATE * 2, 28);
  buffer.writeUInt16LE(2, 32);
  buffer.writeUInt16LE(16, 34);
  buffer.write("data", 36, "ascii");
  buffer.writeUInt32LE(dataLength, 40);
  for (let i = 0; i < samples.length; i += 1) {
    const sample = Math.max(-1, Math.min(1, samples[i]));
    buffer.writeInt16LE(Math.round(sample * 32767), 44 + i * 2);
  }
  return buffer;
}

function fft(real, imaginary) {
  const length = real.length;
  for (let i = 1, j = 0; i < length; i += 1) {
    let bit = length >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      [real[i], real[j]] = [real[j], real[i]];
      [imaginary[i], imaginary[j]] = [imaginary[j], imaginary[i]];
    }
  }
  for (let size = 2; size <= length; size <<= 1) {
    const angle = -2 * Math.PI / size;
    const stepReal = Math.cos(angle);
    const stepImaginary = Math.sin(angle);
    for (let start = 0; start < length; start += size) {
      let twiddleReal = 1;
      let twiddleImaginary = 0;
      for (let offset = 0; offset < size / 2; offset += 1) {
        const even = start + offset;
        const odd = even + size / 2;
        const oddReal = real[odd] * twiddleReal - imaginary[odd] * twiddleImaginary;
        const oddImaginary = real[odd] * twiddleImaginary + imaginary[odd] * twiddleReal;
        real[odd] = real[even] - oddReal;
        imaginary[odd] = imaginary[even] - oddImaginary;
        real[even] += oddReal;
        imaginary[even] += oddImaginary;
        const nextReal = twiddleReal * stepReal - twiddleImaginary * stepImaginary;
        twiddleImaginary = twiddleReal * stepImaginary + twiddleImaginary * stepReal;
        twiddleReal = nextReal;
      }
    }
  }
}

function dcodeColor(byteValue) {
  const palette = [
    [0, 0, 0], [75, 0, 159], [104, 0, 251], [131, 0, 255], [155, 18, 157],
    [175, 37, 0], [191, 59, 0], [206, 88, 0], [223, 132, 0],
    [240, 188, 0], [255, 252, 0],
  ];
  return palette[Math.min(10, Math.floor((byteValue / 255) * 10))];
}

function analyzerBytes(samples, endSample) {
  const real = new Float64Array(FFT_SIZE);
  const imaginary = new Float64Array(FFT_SIZE);
  for (let i = 0; i < FFT_SIZE; i += 1) {
    const sourceIndex = endSample - FFT_SIZE + i;
    const source = sourceIndex >= 0 && sourceIndex < samples.length ? samples[sourceIndex] : 0;
    const alpha = 0.16;
    const a0 = (1 - alpha) / 2;
    const a1 = 0.5;
    const a2 = alpha / 2;
    const window = a0 - a1 * Math.cos(2 * Math.PI * i / FFT_SIZE)
      + a2 * Math.cos(4 * Math.PI * i / FFT_SIZE);
    real[i] = source * window;
  }
  fft(real, imaginary);
  const bytes = new Uint8Array(FFT_SIZE / 2);
  for (let bin = 0; bin < bytes.length; bin += 1) {
    const magnitude = 2 * Math.hypot(real[bin], imaginary[bin]) / FFT_SIZE;
    const decibels = 20 * Math.log10(Math.max(magnitude, 1e-12));
    bytes[bin] = Math.round(255 * Math.max(0, Math.min(1, (decibels + 100) / 70)));
  }
  return bytes;
}

function renderDcodePreview(samples) {
  const pixels = Buffer.alloc(DCODE_WIDTH * DCODE_HEIGHT * 4, 0);
  for (let i = 3; i < pixels.length; i += 4) pixels[i] = 255;
  const hop = SAMPLE_RATE / (60 * DCODE_SCROLL_SPEED);
  const frameCount = Math.ceil(samples.length / hop);
  for (let frame = 0; frame < frameCount; frame += 1) {
    for (let y = 0; y < DCODE_HEIGHT; y += 1) {
      const rowStart = y * DCODE_WIDTH * 4;
      pixels.copyWithin(rowStart, rowStart + 4, rowStart + DCODE_WIDTH * 4);
      pixels.fill(0, rowStart + (DCODE_WIDTH - 1) * 4, rowStart + DCODE_WIDTH * 4);
      pixels[rowStart + DCODE_WIDTH * 4 - 1] = 255;
    }
    const frequencyData = analyzerBytes(samples, Math.round(frame * hop));
    for (let displayIndex = 0; displayIndex < frequencyData.length; displayIndex += 1) {
      const bin = dcodeLogScale(displayIndex, frequencyData.length);
      const color = dcodeColor(frequencyData[bin]);
      const y = Math.max(0, Math.min(
        DCODE_HEIGHT - 1,
        DCODE_HEIGHT - 1 - Math.round(displayIndex / frequencyData.length * DCODE_HEIGHT),
      ));
      const destination = (y * DCODE_WIDTH + DCODE_WIDTH - 1) * 4;
      pixels[destination] = color[0];
      pixels[destination + 1] = color[1];
      pixels[destination + 2] = color[2];
      pixels[destination + 3] = 255;
    }
  }
  const previewScale = 3;
  const enlarged = Buffer.alloc(DCODE_WIDTH * previewScale * DCODE_HEIGHT * previewScale * 4);
  const enlargedWidth = DCODE_WIDTH * previewScale;
  for (let y = 0; y < DCODE_HEIGHT; y += 1) {
    for (let x = 0; x < DCODE_WIDTH; x += 1) {
      const source = (y * DCODE_WIDTH + x) * 4;
      for (let dy = 0; dy < previewScale; dy += 1) {
        for (let dx = 0; dx < previewScale; dx += 1) {
          const destination = ((y * previewScale + dy) * enlargedWidth
            + x * previewScale + dx) * 4;
          enlarged[destination] = pixels[source];
          enlarged[destination + 1] = pixels[source + 1];
          enlarged[destination + 2] = pixels[source + 2];
          enlarged[destination + 3] = 255;
        }
      }
    }
  }
  return encodePng(enlargedWidth, DCODE_HEIGHT * previewScale, enlarged);
}

function crc32(buffer) {
  let crc = 0xffffffff;
  for (const byte of buffer) {
    crc ^= byte;
    for (let bit = 0; bit < 8; bit += 1) {
      crc = (crc >>> 1) ^ ((crc & 1) ? 0xedb88320 : 0);
    }
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function pngChunk(type, data) {
  const typeBuffer = Buffer.from(type, "ascii");
  const chunk = Buffer.alloc(12 + data.length);
  chunk.writeUInt32BE(data.length, 0);
  typeBuffer.copy(chunk, 4);
  data.copy(chunk, 8);
  chunk.writeUInt32BE(crc32(Buffer.concat([typeBuffer, data])), 8 + data.length);
  return chunk;
}

function encodePng(width, height, rgba) {
  const signature = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  const header = Buffer.alloc(13);
  header.writeUInt32BE(width, 0);
  header.writeUInt32BE(height, 4);
  header[8] = 8;
  header[9] = 6;
  const scanlines = Buffer.alloc(height * (1 + width * 4));
  for (let y = 0; y < height; y += 1) {
    const destination = y * (1 + width * 4);
    scanlines[destination] = 0;
    rgba.copy(scanlines, destination + 1, y * width * 4, (y + 1) * width * 4);
  }
  return Buffer.concat([
    signature,
    pngChunk("IHDR", header),
    pngChunk("IDAT", zlib.deflateSync(scanlines, { level: 9 })),
    pngChunk("IEND", Buffer.alloc(0)),
  ]);
}

function sha256(buffer) {
  return crypto.createHash("sha256").update(buffer).digest("hex");
}

function main() {
  const root = path.resolve(__dirname, "..");
  const organizerDirectory = __dirname;
  const publicDirectory = path.join(root, "public");
  fs.mkdirSync(organizerDirectory, { recursive: true });
  fs.mkdirSync(publicDirectory, { recursive: true });

  if (FLAG_LINES.join("") !== FLAG) throw new Error("FLAG_LINES must reconstruct FLAG exactly");
  const grid = buildTextGrid(FLAG_LINES);
  const samples = synthesize(grid);
  const wav = wavBuffer(samples);
  const preview = renderDcodePreview(samples);
  const publicWavPath = path.join(publicDirectory, "audio.wav");
  const previewPath = path.join(organizerDirectory, "verification.png");
  fs.writeFileSync(publicWavPath, wav);
  fs.writeFileSync(previewPath, preview);

  const duration = samples.length / SAMPLE_RATE;
  const manifest = {
    flag: FLAG,
    flagLines: FLAG_LINES,
    sampleRate: SAMPLE_RATE,
    channels: 1,
    bitsPerSample: 16,
    durationSeconds: Number(duration.toFixed(3)),
    fftSizeTarget: FFT_SIZE,
    scrollSpeedTarget: DCODE_SCROLL_SPEED,
    logarithmicScaleTarget: true,
    toneFrequencyBandsHz: ROW_FREQUENCIES.map((frequencies) => frequencies.map(
      (frequency) => Number(frequency.toFixed(3)),
    )),
    wavSha256: sha256(wav),
  };
  fs.writeFileSync(
    path.join(organizerDirectory, "manifest.json"),
    `${JSON.stringify(manifest, null, 2)}\n`,
  );

  console.log(`Wrote ${path.relative(root, publicWavPath)} (${wav.length} bytes)`);
  console.log(`Wrote ${path.relative(root, previewPath)} (3x view of dCode's ${DCODE_WIDTH}x${DCODE_HEIGHT} canvas)`);
  console.log(`SHA-256 ${manifest.wavSha256}`);
}

main();
