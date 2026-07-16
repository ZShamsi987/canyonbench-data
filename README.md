# CanyonBench data

<p align="center">
  <img src="docs/media/flight_strip.jpg" width="100%" alt="Six frames from the team's high-altitude balloon flight at 3 to 24 km, over canyon country near Lake Powell">
</p>

Frames from the downward camera of our NASA TechRise high-altitude balloon payload, flown
over the Glen and Marble Canyon corridor near Page, Arizona, to about 24 km, with per-frame
telemetry and the payload's six-channel spectral readings. The code that extracts and
processes them is in [canyonbench](https://github.com/ZShamsi987/canyonbench).

| Folder | Contents |
|:--|:--|
| `flight/frames/` | 374 frames, named by seconds since the start of the flight log |
| `flight/frames.csv` | GPS position and altitude, pressure, temperature, spectral readings and image quality per frame |
| `flight/checksums.sha256` | SHA-256 of every frame |
| `manifests/` | Documented example site and source manifests for the benchmark |

`python scripts/validate.py` checks every frame against its checksum and its telemetry row,
and CI runs it on every push.

Licensed under CC BY 4.0; see [LICENSE.md](LICENSE.md).
