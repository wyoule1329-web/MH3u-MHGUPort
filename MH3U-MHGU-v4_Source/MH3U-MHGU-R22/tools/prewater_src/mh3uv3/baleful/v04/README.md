# Gigginox pair v4

The working merged Baleful v3 installation is the input. The builder reads three files and verifies their SHA-256 values before generating a separate update. No game archives or executables are bundled in the source kit.

## Rebuild

Use Python 3.10 or newer with assertions on. From this source folder, use a copy of the merged mod called V3 containing exefs and romfs.

```sh
python sweepfix.py V3
python verify.py V3
```

For separate inputs the two enemy archives are in the v3 release. The module comes from Baleful v1 and stayed the same through v3.

```sh
python sweepfix.py Gigginox-and-Baleful-v2-to-v3.zip --module Baleful-Gigginox-G2-v1-for-v20.zip
python verify.py Gigginox-and-Baleful-v2-to-v3.zip Baleful-Gigginox-G2-v1-for-v20.zip
```

These steps use only the standard library. For optional offline tests, make sure V3 contains the original three files. Extract the new installer into Patch, then run

```sh
python -m pip install -r requirements.txt
python coverage_check.py
python swing_test.py
python test_hunt.py
python battlecheck.py
```

## Collision changes

The existing motion controller requests a hit once per pass. This update leaves that controller and its frame windows intact. The table in subsdk1 changes only the four leading tail group selectors from 4 to 14. The section checksum is refreshed. The mouth continues to request 29. Group 4 stays available at its original size to unrelated attacks. The two ordinary records using 29 move to group 24, which previously held an identical shape. Verification resolves every ordinary attack to compare the contact data before and after.

Both groups now have four shapes. A radius of 205 around each end keeps successive positions connected at native animation sampling. A short capsule across the rim follows the joint rotation. The neck and tail segments widen along their respective chains. The active windows, power, reactions, and models stay intact. Hunter attacks against monster parts still use the original body data.

The geometry test evaluates the existing motion tracks, weights and inverse binds, then samples points on the mouth and tail meshes for each active frame. It uses vertices with leading joint indices 22 through 24 for the mouth and 39 through 41 for the tail. Percentages count sampled vertices inside the union of shapes. They are independent of hunter movement, invulnerability frames or hit probability. The ARM harness simulates game calls. Live Suyu contact behavior remains to be confirmed.
