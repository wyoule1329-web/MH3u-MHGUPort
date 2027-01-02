from pathlib import Path
import zipfile,hashlib
folder=Path('Sandy-Plains-v5');out=folder/'build'
f=folder/'src/BUILD.md'
s=f.read_text().replace('# Sandy Plains G★1 update v3','# Sandy Plains v5 • Pub hunts and Harvest Tour')
s=s.replace('The installer changes two shared v5 files and adds 115 files.','The overlay changes two shared files and adds 268 files to the Lucent base.')
s=s.replace('The SHA-256 of the base ZIP',"""For the hunts, also include the Cafe enemy archives under `scratch/3u/arc/enemy` for em001, em006, em008, em012, em047, em058, em062 and em064. Under `scratch/gu/nativeNX`, provide `loc/arc/resident.arc`, the GU quests q0011204, q0011231, q0011403 and q0011405 under loc/arc/quest with .arc extensions, and em032_00.arc, em044_00.arc and em056_00.arc under arc/enemy.
- The SHA-256 of the base ZIP""")
s=s.replace('python -u src/release.py','python src/prepare.py\npython -u src/release.py').replace('python -u src/guide.py build','python src/publish.py build\npython -u src/guide.py build MH3U-Port-Lucent-v5.zip').replace('scratch/sp3','scratch/sp5')
i=s.index('The `--reuse-scenes');j=s.index('- Use the first MH3U',i)
s=s[:i]+"""The optional --reuse-scenes developer shortcut depends on intermediate files from the original workspace. Omit it for a clean build. The source archive includes the nine guide renders.

## Hunt design

SandyPlainsV5.zip contains 270 paths. Install it over the existing MH3U-Port mod by merging the one matching folder. The four numbered archives are disjoint selections of the same paths. Restore your backed-up mod folder and corresponding save to go back to a previous version.

The Harvest Tour keeps its slot. Fifteen 50-minute hunts start at camp. Quest IDs 11278 through 11292 use separate unlock anchors per star. The ARM extension fixes completion award counting for hunt ranks that differ from the digits of the quest IDs. It uses the existing Definitive installation for the additional actors, their materials and their classes. This release assumes the same installed set as the full Lucent v5 base. Ranks, starting areas, payout and scaling are choices for this port. Great Jaggi uses the available Definitive material table and a G1-scaled fight. The English quest text is original. Several non-English entries retain English names and titles.

- In huntroutes.py the Wii U map 2 branches supply normal destination weights for Rathian, Pink Rathian, Azure Rathalos, Diablos, Black Diablos, Great Jaggi, Nibelsnarf and Barroth. Great Jaggi has two patterns in script group 1, entry 6. This build uses the second pattern. Movement points are checked against Sandy Plains collision. The two horned wyverns have an additional tunnel connection to the nest.
- extras.py adapts the installed Dunes movement choices to Sandy Plains for the other seven hunts. Brute Tigrex shares Tigrex routes and White Monoblos shares Monoblos routes. Sleep and food locations are assigned per habitat. Stay timers, attacks and animation use the host game and mod. Pathfinding, retreats, transitions during combat, day lighting and full quest play still need game tests.
- Nibelsnarf uses the regular GU monster. Quest 11279 loads an alternate copy of the three sandy rooms. The nine extra mounds use the em056 camouflage mesh from the user's data and local camouflage sand materials. They remain stationary and non-solid. GU's native monster effects can still run. Exact timing of dummy creation and removal is not reproduced.
- The runtime copies the Dunes descriptor when a Sandy Plains quest is active and adds 20 route lookups. The map-specific resource names retain their original hash suffix. It selects the Sandy Plains folder for local motion data and keeps other stages isolated. Native file IDs are resolved at runtime. The verifier uses mock GU registry entries for those lookups.
- In areas 8 through 10 the GU day Dunes lighting donor has HazeFilter Move and Draw turned off. Climate is independent. Outdoor ambient and directional lighting, sky, and terrain were brightened with highlights limited.

## Shared field data

"""+s[j:]
s=s.replace('The three hot rooms retain native heat shimmer.','The three hot rooms keep heat damage and Cool Drink protection.').replace('Outdoor light gains are reduced.','Outdoor light gains use the daylight settings in climate.py.').replace('## Existing v2 features','## Player traversal').replace('mod.py, sbc.py, tex.py and arcpack.py','mod.py, sbc.py, tex.py, xfs.py, waypoint.py and arcpack.py')
s=s.replace('Other quests retain their existing routing.','Quests outside the Sandy Plains set retain their previous routing.')
s=s.replace('The latter deactivates the new resources and leaves the paths listed in new-files.txt unused.','The build creates a reverse overlay for the Lucent v5 base. It deactivates the new resources and leaves the extra paths listed in new-files.txt unused.')
f.write_text(s)
for p in [*out.glob('SandyPlainsV5*.zip'),out/'SandyPlainsV5-Guide.html']:
    dest=Path(p.name)
    if not dest.exists():dest.hardlink_to(p)
    assert dest.samefile(p)
    dest.chmod(0o644)
with zipfile.ZipFile('SandyPlainsV5.zip') as z,zipfile.ZipFile('SandyPlainsV3.zip') as v3:
    assert set(v3.namelist())<=set(z.namelist())
    changed=[n for n in z.namelist() if n not in v3.namelist() or z.read(n)!=v3.read(n)]
    (out/'changed-from-v3.txt').write_text('\n'.join(changed)+'\n')
    print(len(changed),'paths changed from V3')
p=Path('SandyPlainsV5-Tools.zip')
with zipfile.ZipFile(p,'w',compression=8) as z:
    for k in sorted((folder/'src').iterdir()):
        if k.is_file():z.write(k,str(k.relative_to(folder)))
    for name in ['SHA256SUMS.txt','test.log','build.log','new-files.txt','changed-from-v3.txt']:z.write(out/name,name)
    for k in sorted(Path('scratch/sp5').glob('v*.png')):z.write(k,str(k))
p.chmod(0o644)
with zipfile.ZipFile(p) as z:assert z.testzip()==None and len([n for n in z.namelist() if n.endswith('.png')])==9
print('Kit checked')
