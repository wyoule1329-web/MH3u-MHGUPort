/* MHGU 1.4, PreWater with Gigginox/Baleful v5 through Gear v8.
 * The menu reads header entries before the usual character merge.
 * Present only the six drawable copies and the matching class in RAM.
 * The original loaders and split logic always receive the unmodified records.
 */
typedef unsigned char u8;
typedef unsigned int u32;
typedef int (*handler)(u32 *);
#define IMAGE 0x4eb898u
#define SLOT 0x11f8c4u
#define LINK 0x50beu
#define CLASS 0x240u
#define WORN(k) (0x110u + 44u * (k))
#define PIECE 36u

extern __attribute__((visibility("hidden"))) int game_read(u32 *), game_parse(u32 *), game_pack(u32 *), game_write(u32 *);
extern __attribute__((visibility("hidden"))) const u8 cache[3][0x8000], status[3], keep[3], blocked[3];
extern __attribute__((visibility("hidden"))) const u32 cache_n[3], pair_n[3];
extern __attribute__((visibility("hidden"))) const u8 *const pair[3], *const live[3];

/* Dedicated zero-filled storage added to the end of the module. No save
 * format change and no use of the live character or the merge journal. */
struct appearance { u8 part[6][PIECE], weapon_class; };
struct view {
    u32 offset;
    u8 link[16];
    struct appearance original, shown;
};
static struct view view[3];

static u32 half(const u8 *p) { return p[0] | ((u32)p[1]<<8); }
static u32 word(const u8 *p) { return half(p) | (half(p+2)<<16); }
static void copy(u8 *d, const u8 *s, u32 n) {
    while (n--) *d++=*s++;
}
static int equal(const u8 *a, const u8 *b, u32 n) {
    while (n--) if (*a++!=*b++) return 0;
    return 1;
}
static int named(const u8 *p, const char *s) {
    while (*s) if (*p++!=(u8)*s++) return 0;
    return *p==0;
}
static u8 *image(u32 *regs, int reading) {
    const u8 *m=(const u8 *)regs[4];
    if (!m || (int)word(m+0xcc4)<1 || word(m+0x48)!=IMAGE) return 0;
    if (reading && (word(m+0x24) || (!named(m+0xe98,"system") &&
                                   !named(m+0xe98,"system_backup")))) return 0;
    return (u8 *)word(m+0x44);
}

/* save_read_c has already verified size, version, check word and record
 * boundaries for both files, and selected the equipment sequence. Match
 * both link and replacement bytes. Ignore aside, box and non-visual records. */
static void records(struct appearance *a, const u8 *file, u32 off, u32 size) {
    while (off+4<=size) {
        const u8 *r=file+off;
        u32 len=half(r+2);
        off+=4+len;
        if (off>size) return;
        if (r[0]!=3 || len<6) continue;
        u32 at=word(r+4), n=half(r+8);
        if (len!=6+2*n) continue;
        const u8 *src=r+10;
        if (at==CLASS && n==1 && a->weapon_class==src[1] && src[0]<15)
            a->weapon_class=src[0];
        if (n!=PIECE) continue;
        for (u32 i=0;i<6;++i) {
            if (at==WORN(i) && equal(a->part[i],src+PIECE,PIECE))
                copy(a->part[i],src,PIECE);
        }
    }
}

/* Only IDs registered in this merged version. Type 12 is unused in GU. */
static const u8 first[]={137,129,132,127,109,0,110,127,110,115,108,126,112,83,81};
static const u8 last[]={191,195,186,182,159,0,155,187,155,174,161,172,149,111,100};
static int drawable(const u8 *p, u32 i, u32 cls) {
    u32 kind=p[0]&31, id=half(p+2);
    if (i) return kind==i && id>=1287 && id<=1419;
    return cls<15 && cls!=5 && kind==7+cls && id>=first[cls] && id<=last[cls];
}

static void show(u8 *base, u32 k) {
    struct view *v=&view[k];
    v->offset=0;
    u32 off=word(base+16+4*k);
    if (!base[4+k] || off<0x20 || off>IMAGE-SLOT) return;
    u8 *slot=base+off, *l=slot+LINK;
    if (word(l)!=0x4c44484d || !word(l+4) || l[12]<1 || l[12]>3 ||
        slot[CLASS]>=15) return;
    const u8 *main_file=cache[k];
    u32 len=cache_n[k], seq=word(l+12)>>8;
    if (l[12]==1 && (status[k]!=1 || keep[k] || len<32 || len>0x8000 ||
          word(main_file+8)!=len || word(main_file+16)!=word(l+4) ||
          word(main_file+20)>word(l+8))) return;
    struct appearance *orig=&v->original,*out=&v->shown;
    for (u32 i=0;i<6;i++) copy(orig->part[i],slot+WORN(i),PIECE);
    orig->weapon_class=slot[CLASS];
    copy((u8*)out,(u8*)orig,sizeof *out);
    if (l[12]==1) records(out,main_file,32,len);
    /* The pair split happens first at save time. Reverse it last. */
    const u8 *p=pair[k];
    len=pair_n[k];
    if (seq && live[0] && !blocked[k] && p && len>=32 && len<=0x18000 &&
        word(p+8)==len && word(p+16)==word(l+4) && word(p+20)==seq &&
        half(p+24)<=2000)
        records(out,p,32+PIECE*half(p+24),len);
    copy(v->link,l,16);
    for (u32 i=0;i<6;i++) {
        if (!drawable(out->part[i],i,out->weapon_class) ||
            equal(orig->part[i],out->part[i],PIECE)) {
            copy(out->part[i],orig->part[i],PIECE);
            if (!i) out->weapon_class=orig->weapon_class;
            continue;
        }
        v->offset=off;
        copy(slot+WORN(i),out->part[i],PIECE);
        if (!i) slot[CLASS]=out->weapon_class;
    }
}

/* Never retain or dereference a pointer to a previous save scene.
 * Check the slot offset and link again, then undo only copies we showed
 * that still match. A newly edited or replaced slot wins. */
static void restore(u8 *base, u32 k) {
    struct view *v=&view[k];
    u32 off=v->offset;
    if (!off || off>IMAGE-SLOT || off!=word(base+16+4*k)) return;
    u8 *slot=base+off;
    if (!equal(slot+LINK,v->link,16)) return;
    for (u32 i=0;i<6;i++) {
        if (!equal(v->original.part[i],v->shown.part[i],PIECE) &&
            equal(slot+WORN(i),v->shown.part[i],PIECE)) {
            copy(slot+WORN(i),v->original.part[i],PIECE);
            if (!i && slot[CLASS]==v->shown.weapon_class)
                slot[CLASS]=v->original.weapon_class;
        }
    }
    v->offset=0;
}
static void before_stream(u32 *regs) {
    const u32 *stream=(const u32 *)regs[1];
    if (!stream || !stream[3]) return;
    u8 *base=(u8 *)stream[3];
    u32 off=stream[2]-stream[3];
    if (off>IMAGE-SLOT || off<0x20) return;
    for (u32 k=0;k<3;k++) if (view[k].offset==off) restore(base,k);
}
int preview_read(u32 *regs) {
    int result=game_read(regs);
    u8 *base=image(regs,1);
    if (base) for (u32 k=0;k<3;k++) show(base,k);
    return result;
}
int preview_parse(u32 *regs) {
    before_stream(regs);
    return game_parse(regs);
}
int preview_pack(u32 *regs) {
    before_stream(regs);
    return game_pack(regs);
}
int preview_write(u32 *regs) {
    /* Restore all slots even if this write has no marked character. */
    u8 *base=image(regs,0);
    if (base) for (u32 k=0;k<3;k++) restore(base,k);
    return game_write(regs);
}
