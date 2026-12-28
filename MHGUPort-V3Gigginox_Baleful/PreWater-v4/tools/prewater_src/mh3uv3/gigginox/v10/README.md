# Gigginox G2 v10

This source kit rebuilds the delayed poison bomb update for the v9 Gigginox mod on MHGU 1.4. See Install.txt for Suyu installation and rollback. This kit contains no game archives. Use the original files supplied with your project.

## Build

Use Python 3.12 with assertions enabled and a new output directory. Run in the extracted kit.

```sh
python -m pip install -r requirements.txt
python build10.py --v9 /path/to/installed-v9 --gu /path/to/romfs --out release
```

The v8 and v9 patches changed only the module. The v6-to-v7 update ZIP therefore contains the same boss archive as an installed v9 mod. You can also supply that ZIP and the original MHGU ROMFS ZIP, or the corresponding individual ARC files.

```sh
python build10.py --v9 Gigginox-G2-v6-to-v7.zip --gu /path/to/em004_00.arc --out release
```

The builder checks both archive fingerprints, modifies a copy in memory, reopens the generated ZIP and tests the actual packaged ARC. It writes the update and upgrade.json only after the tests pass.

## Timing

| Motion | Ground contact | Burst | Active venom ticks | Loop point |
| --- | ---: | ---: | ---: | ---: |
| 2/28 | 70 | 160 | 160–189 | 192 |
| 2/37 | 54 | 144 | 144–173 | 192 |

Both attacks give 90 motion ticks from ground contact to detonation. The sac expands, pulses twice, then collapses as the cloud starts. Its four control points use the existing skinned mesh in the normal and enraged body draws. Sampling the actor root each tick keeps the sac at ground level during the body motion. The attack remains part of the monster's action. A stagger or other interruption can cancel the burst. The duration in seconds depends on animation playback speed.

## Effect and contact

A private copy of the Basarios gas effect uses the existing matching models and textures in Gigginox's archive. New motion cues select the purple gas and low ring. They use the same local center as the venom hit. The damaging window ends before the motion loop. The radius, venom strength, damage and other status fields are preserved. Dissipating particles can outlast the active hit.

The effect is inserted immediately before the PEL that references it. The original resources keep their relative ordering. Code reading this new archive should resolve subsequent resources by path and type. The old model-only event is unchanged and its legacy model remains hidden. The new detonation uses the motion effect timeline. The patch requires the existing v9 module for the earlier hunt behavior and rage changes.

## Verification

verify10.py checks both complete 275-tick animations and their event timelines, reconstructs the weighted sac geometry, confirms both hit windows, and compares all other resources with v9. No emulator or live player collision is simulated by the rebuild. Confirm the cloud placement, status application and timing in Suyu.

The update scripts are licensed under GPL-3.0-or-later. See LICENSE and UPSTREAM-CREDITS.md.
