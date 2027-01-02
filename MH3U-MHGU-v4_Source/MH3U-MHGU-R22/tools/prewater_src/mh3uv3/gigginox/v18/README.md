# Gigginox G2 v18

This source builds a one-file update for The Creeping Venom (11162) on the existing MHGU 1.4 mod. See Install.txt for installation and rollback. The update changes exefs/subsdk1. It keeps the v17 archives and IPS.

## Rebuild

The release used Python 3.12.14 and zlib 1.3.2. Run with assertions enabled from this extracted source directory. Choose a new output directory. The builder checks the v17 module, boss archive, small monster archive and quest against recorded SHA-256 hashes before changing anything.

```sh
python -m pip install -r requirements.txt
python build18.py --v17 /path/to/installed-v17 --out release
```

Alternatively, supply the earlier incremental updates that contain the four inputs.

```sh
python build18.py --v17 Gigginox-G2-v16-to-v17.zip --quest Gigginox-G2-v15-to-v16.zip --small Gigginox-G2-v13-to-v14.zip --out release
```

For additional pose checks, extract the update over a separate working copy of v17 and run the following commands.

```sh
python -m pip install numpy scipy
python geometry18.py /path/to/merged-v18
python dimensions17.py /path/to/merged-v18
```

## Visibility

The two early body switches now set groups 16 and 17 in a single mask write. If only one material has loaded, its matching body stays selected. A third check runs in the ordinary unit update alongside the existing action and part checks. It restores the draw flag for a living Gigginox with a loaded body in the local hunter's area. This leaves AI scheduling, room transitions, cleanup, wound selection and the opaque v17 textures in place. Venom and other effects still render.

## Sweep collisions

The front passes use the head and neck. The two rear passes follow different tail shapes. Timing and attack power come from base MH3U em004 motion 47 (rows 2 and 13) and motion 79 (rows 26 and 27). The front uses power 30 then 50. The rear uses 25 then 40. These values are inputs to normal game damage calculation. The seven GU motions run at different rates. The last one or two frames of the rear returns are excluded where the tail has left the capsule. See sweeps18.py for the half-open intervals.

The action handler requests one native attack per pass in slot 1. A per-call record copy supplies the shape, reaction, power and remaining duration. The copy hook checks ownership, destination and record. The original template stays intact. A serial check protects newer attacks on interruption and recovery. Quest initialization clears the 36 bytes of sweep state.

## Testing limits

The builder executes the new ARM paths in Unicorn with simulated game state and game calls. The geometry check evaluates the shipped skeleton, motion tracks and collision shapes. Neither check renders the fight or runs the game's damage resolver. Verify both passes in Suyu, including rage, interruptions and area changes. See Verification.txt in the release folder for the separate merged-project checks.
