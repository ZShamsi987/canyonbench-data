# Balloon-flight frames

<p align="center">
  <img src="../docs/media/flight_strip.jpg" width="100%" alt="Six frames from the balloon flight at 3, 8, 13, 18, 22 and 24 km GPS altitude over canyon country near Lake Powell">
</p>

CanyonBench started with a payload that our team built for NASA's TechRise Student
Challenge and flew on a high-altitude balloon over the Glen and Marble Canyon corridor near
Page, Arizona, to about 24 km. These are frames from the payload's downward camera. In the
benchmark they do one job: they calibrate the photometric degradations (haze, contrast,
sharpness, saturation, exposure clipping) applied to the 240 degraded views, so that those
degradations come from measured high-altitude imagery rather than guesses. They are not
benchmark labels.

## Files

| File | Contents |
|:--|:--|
| `frames/img_SSSSSS.jpg` | 374 frames, 1280 × 1080, named by seconds since the start of the flight log. The left third of the sensor, which the payload rig obstructs, is already cropped. |
| `frames.csv` | One row per frame: flight phase (Launching or Floating), seconds since log start, GPS latitude, longitude and altitude (metres above sea level), heading, pressure, temperature, the payload's six-channel spectral readings (violet to red), image quality measures, perceptual hash, and the segment used for splitting. |
| `calibration.json` | Quantiles of the degradation proxies over all 377 calibration frames, with each source frame's SHA-256. The code reads this file when it renders degraded views. |
| `checksums.sha256` | SHA-256 of every frame in `frames/`. |

## How the frames were made

The camera recorded video. The code repository's flight-data commands recover the
operational segment of the flight log (`canyonbench flight-log`), order the video clips
(`clips`), align video time to the flight clock with one auditable offset (`sync`), extract
one frame per second and crop the obstructed third (`extract`, `name-frames`), join every
frame to telemetry and compute quality measures (`build-frames`), and remove near-duplicates
before drawing geographically separated splits (`sample`).

## What is withheld

Three of the 377 calibration frames were taken within about 700 m of the launch pad and
show the launch facility at close range, so they are not published. `calibration.json`
still lists their hashes, because the calibration was computed with them.

## Caveats

The camera's absolute clock was not valid, so frame times come from the flight log through
the sync offset. The logged velocities were always zero, so they are omitted; the heading
and spectral channels were not validated, so treat those columns as raw sensor output. Colours
are as recorded, with the camera's blue cast at altitude.
