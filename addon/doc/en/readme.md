# ClimaSpeak — NVDA Add-on

NVDA add-on that announces the weather with keyboard gestures, without opening a browser or another application.

Documentación en español: [readme en español](https://github.com/GaryMp/clima_speak/blob/master/addon/doc/es/readme.md)

## Features

- Full weather summary: condition, temperature, humidity and wind
- Separate gestures for temperature and feels-like, current condition, wind and humidity, and the location in use
- Automatic location detection by IP, or a city configured manually
- Celsius or Fahrenheit
- Optional sounds for each weather condition (sun, rain, storm, snow, fog, wind…)
- Optional automatic announcements every 15 minutes up to every 6 hours
- Results cached for 10 minutes to avoid repeated requests
- Weather text in NVDA's language when the weather service supports it

## Installation

1. Download the latest `.nvda-addon` file from [Releases](https://github.com/GaryMp/clima_speak/releases/latest).
2. Open the file and confirm the installation in NVDA.
3. Restart NVDA when prompted.

## Configuration

Go to **NVDA menu → Preferences → Settings → ClimaSpeak** to set:

- City (leave empty for automatic detection)
- Temperature units (Celsius or Fahrenheit)
- Play weather sounds
- Automatic announcement interval (disabled by default)

## Gestures

No default gestures are assigned, to avoid conflicts with other add-ons. Assign your own in **NVDA menu → Preferences → Input Gestures → Weather**:

| Action |
|---|
| Announce full weather summary |
| Announce current temperature |
| Announce weather condition |
| Announce wind speed and humidity |
| Announce the location being used for weather |

## Requirements

- NVDA 2019.3 or later
- Internet connection

## Data source

Weather data comes from [wttr.in](https://wttr.in), a free service that requires no account or API key.

## For developers

Python add-on for NVDA with a settings panel integrated into NVDA's settings dialog. The condition sounds are synthetic WAV files generated with `generate_sounds.py`.

Build the add-on with:

```bash
scons
```

Requires Python, SCons and the `markdown` package.

## Author and license

Created by Gary Darío Muñoz Peña ([@GaryMp](https://github.com/GaryMp)).

GNU General Public License version 2. See [COPYING.txt](https://github.com/GaryMp/clima_speak/blob/master/COPYING.txt).
