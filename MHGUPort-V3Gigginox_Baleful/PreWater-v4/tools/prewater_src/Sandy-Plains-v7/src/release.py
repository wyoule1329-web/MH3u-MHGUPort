"""Shared V7 package names and build entry point."""
import sys,hashlib
from fields import *
import scene,tour,land,runtime,mapui,check
import port,hunts,extras
V5='3b8d22fe7f1abe9a4af14b1308f08350c8da015a9da2692aae92a21eae4aa11f'
TUNDRA=NX+'mhgu_de/tundra.bin'
MODULE='exefs/subsdk1'
UPDATE='SandyPlainsV7.zip'
RESTORE='Sandy-Plains-restore-v7.zip'
from climate import daylight,shared_scene
if __name__=='__main__':
    from v7 import build
    build(*map(Path,sys.argv[1:]))
