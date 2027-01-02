from nxmodel import *
from data import db,sections
pwl={int(k[-2:]):d for k,t,d in read(g('loc/arc/resident.arc'))[1] if '\\pwl\\pl_w' in k}
