from release import *
text="""Sandy Hunts V2    |    Update for the six-part Sandy Hunts release

Installation

Close MHGU and back up the current mod folder and save. Extract all three numbered ZIPs into the folder containing MHGU Definitive Edition-MH3uPort. Merge the matching folder and replace files when prompted. Keep the rest of your current installation. The three ZIPs are ordinary archives and can be extracted separately. To roll back, restore your backup.

What changed

• The Coastal Volcano Harvest Tour follows the G2 tours. It retains its quest ID and immediate Paw Pass Ticket. Small Wroggi take the two Ioprey spawn locations.
• The smithy hides the two extra Rarity 9 Baggi series for both Blademaster and Gunner. Baggi X and already owned items retain their IDs.
• The rear feet and shadow on Rust Duramboros now follow the MHGU resting pose. The body height, rig, attacks and hitboxes are unchanged.
• Delex in Sandy Plains Area 9 have a six-point swimming route and a recovery check for a stuck jump or swim. The change covers the tour and 17 hunts.
• Original quests keep their relative order. Added hunts follow their same-rank species, a related target or a similar objective. Quest availability still depends on normal unlocks.

Verification

Offline tests covered the loaded quest order with full and filtered lists, smithy rows, monster selection, the Delex movement routine, collision height along its path and Rust's foot positions. The ZIPs passed integrity checks. Gameplay and rendering still need an in-game check.

Quest placement reference

Each unindented line names an original MHGU quest. The indented quests follow it when available. This lists the installed additions handled by the placement table. Harvest Tours other than Coastal Volcano use their existing tour order. Separate event and special boards are excluded.

"""
def title(q):return ' '.join(ref[q][4].split())
for hub in [False,True]:
 for rank in range(1,15):
  group=[(q,a)for q,a in seating().items()if q in reg and q in ref and (q>=10000)==hub and (12 if q==11197 else ref[q][1])==rank]
  if not group:continue
  heading=('Hub G'+str(rank-10)if rank>10 else ('Hub 'if hub else 'Village ')+str(rank)+'★')
  text+=heading+'\n'+'─'*40+'\n'
  last=None
  for q,a in group:
   if a!=last:text+=title(a)+'\n'
   text+='    + '+title(q)+'\n';last=a
  text+='\n'
text+='SHA-256 checksums\n\n'+''.join(sha256(Path(n).read_bytes()).hexdigest()+'  '+n+'\n' for n in names)
p=Path('SandyHunts-V2-Guide.txt');p.write_text(text);p.chmod(0o644)
