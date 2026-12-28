from remote import *
import py7zr
with py7zr.SevenZipFile(Remote(2)) as z:
 names=z.getnames()
 print(len(names),names[:10])
 json.dump(names,open('sources/2.names.json','w'))
