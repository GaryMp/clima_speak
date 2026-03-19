# -*- coding: utf-8 -*-
# Generates synthetic weather WAV files for ClimaSpeak
# Run once: python generate_sounds.py

import wave, struct, random, math, os

SAMPLE_RATE = 22050
OUTPUT_DIR = os.path.join("addon", "globalPlugins", "climaspeak", "sounds")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def write_wav(name, samples):
    path = os.path.join(OUTPUT_DIR, name)
    with wave.open(path, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SAMPLE_RATE)
        f.writeframes(struct.pack('<' + 'h' * len(samples), *samples))
    print("Generated:", path)


def clamp(v):
    return max(-32767, min(32767, int(v)))


def env(i, n, fade_in=0.12, fade_out=0.15):
    t = i / n
    if t < fade_in:
        return t / fade_in
    if t > (1 - fade_out):
        return (1 - t) / fade_out
    return 1.0


def lowpass(cutoff):
    dt = 1.0 / SAMPLE_RATE
    rc = 1.0 / (2 * math.pi * cutoff)
    a = dt / (rc + dt)
    state = [0.0]
    def filt(x):
        state[0] = a * x + (1 - a) * state[0]
        return state[0]
    return filt


def rain(duration=2.8):
    """Continuous rain: low-pass filtered white noise."""
    n = int(SAMPLE_RATE * duration)
    lp = lowpass(3200)
    out = []
    for i in range(n):
        s = lp(random.uniform(-1, 1)) * env(i, n) * 0.65
        out.append(clamp(s * 32767))
    return out


def stormy(duration=3.2):
    """Heavy rain + thunder boom at 0.4s."""
    n = int(SAMPLE_RATE * duration)
    lp = lowpass(1800)
    thunder_start = int(0.4 * SAMPLE_RATE)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        rain_s = lp(random.uniform(-1, 1)) * 0.55
        thunder = 0.0
        if i >= thunder_start:
            tt = (i - thunder_start) / SAMPLE_RATE
            thunder = math.sin(2 * math.pi * 68 * tt) * math.exp(-tt * 3.5) * 0.9
        s = (rain_s + thunder) * env(i, n, 0.05, 0.2)
        out.append(clamp(s * 32767))
    return out


def windy(duration=3.0):
    """Wind: very low-pass noise with slow amplitude modulation (gusts)."""
    n = int(SAMPLE_RATE * duration)
    lp = lowpass(420)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        gust = 0.45 + 0.55 * math.sin(2 * math.pi * 0.38 * t + 0.5)
        s = lp(random.uniform(-1, 1)) * gust * env(i, n, 0.18, 0.22) * 0.72
        out.append(clamp(s * 32767))
    return out


def sunny(duration=2.2):
    """Sunny: warm C major chord (C5 E5 G5 C6) with smooth attack/release."""
    n = int(SAMPLE_RATE * duration)
    freqs = [(523, 1.0), (659, 0.75), (784, 0.55), (1047, 0.30)]
    total_amp = sum(a for _, a in freqs)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        e = env(i, n, 0.18, 0.32)
        s = sum(a * math.sin(2 * math.pi * f * t) for f, a in freqs) / total_amp * 0.55
        out.append(clamp(s * e * 32767))
    return out


def snowy(duration=2.5):
    """Snow: very soft high-frequency hiss (high-pass approximation)."""
    n = int(SAMPLE_RATE * duration)
    lp = lowpass(500)
    out = []
    for i in range(n):
        noise = random.uniform(-1, 1)
        hp = noise - lp(noise)  # approximate high-pass
        s = hp * env(i, n, 0.25, 0.25) * 0.18
        out.append(clamp(s * 32767))
    return out


def drizzle(duration=2.6):
    """Drizzle: intermittent drops + soft background noise."""
    n = int(SAMPLE_RATE * duration)
    lp = lowpass(4500)
    drop_rate = 5.5
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        phase = (t * drop_rate) % 1.0
        drop = math.exp(-phase / 0.035) * 0.55 if phase < 0.10 else 0.0
        bg = lp(random.uniform(-1, 1)) * 0.12
        s = (random.uniform(-1, 1) * drop + bg) * env(i, n, 0.1, 0.15)
        out.append(clamp(s * 32767))
    return out


def cloudy(duration=2.2):
    """Cloudy: soft medium-frequency wind, calm."""
    n = int(SAMPLE_RATE * duration)
    lp = lowpass(650)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        lfo = 0.38 + 0.12 * math.sin(2 * math.pi * 0.25 * t)
        s = lp(random.uniform(-1, 1)) * lfo * env(i, n, 0.2, 0.2) * 0.42
        out.append(clamp(s * 32767))
    return out


def foggy(duration=3.0):
    """Foggy: low drone (55 Hz) + soft air noise."""
    n = int(SAMPLE_RATE * duration)
    lp = lowpass(320)
    out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        drone = math.sin(2 * math.pi * 55 * t) * 0.38
        air = lp(random.uniform(-1, 1)) * 0.14
        s = (drone + air) * env(i, n, 0.22, 0.30)
        out.append(clamp(s * 32767))
    return out


if __name__ == "__main__":
    write_wav("rain.wav",    rain())
    write_wav("stormy.wav",  stormy())
    write_wav("windy.wav",   windy())
    write_wav("sunny.wav",   sunny())
    write_wav("snowy.wav",   snowy())
    write_wav("drizzle.wav", drizzle())
    write_wav("cloudy.wav",  cloudy())
    write_wav("foggy.wav",   foggy())
    print("All sounds generated.")
