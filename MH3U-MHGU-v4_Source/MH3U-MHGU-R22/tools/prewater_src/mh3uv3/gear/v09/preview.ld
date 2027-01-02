/* All external references are PC relative, taken from the locked module. */
game_read = 0x29e30;
game_parse = 0x2a818;
game_pack = 0x281a0;
game_write = 0x28710;
cache = 0x1ec3b3;
status = 0x1ec3b0;
cache_n = 0x2043b4;
keep = 0x2043d0;
pair_n = 0x227ffc;
pair = 0x228008;
blocked = 0x2043c0;
live = 0x1e57d4;
SECTIONS {
  . = 0x16f000;
  .text : { *(.text*) *(.rodata*) }
  .got : { *(.got .got.*) }
  ASSERT(SIZEOF(.got)==0, "absolute references prohibited")
  ASSERT(. <= 0x170000, "preview exceeds free code")
  . = 0x252000;
  .bss (NOLOAD) : { *(.bss*) }
  ASSERT(. <= 0x253000, "preview state exceeds private page")
  /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) }
}
