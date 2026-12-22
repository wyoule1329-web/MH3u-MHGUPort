from html.parser import HTMLParser
from base64 import b64decode
from PIL import Image
from io import BytesIO
from pathlib import Path
import sys
from volcanic import QIDS,H
from expedition import NOTES
class Guide(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.links=set();self.imgs=0;self.hunts=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids
            self.ids.add(a['id'])
        if tag=='a':
            assert a['href'].startswith('#')
            self.links.add(a['href'][1:])
        if tag=='img':
            assert a['src'].startswith('data:image/')
            with Image.open(BytesIO(b64decode(a['src'].split(',')[1],validate=True))) as im:
                im.load()
            self.imgs+=1
        if tag=='details':self.hunts+=1
if __name__=='__main__':
    html=Path(sys.argv[1]).read_text()
    check=Guide();check.feed(html);check.close()
    assert check.hunts==len(QIDS)==13
    assert check.links<check.ids and {f'zone{a}'for a in range(11)}<=check.links
    for q,m in QIDS.items():
        assert f'Quest {q}' in html and NOTES[m][0] in html and H[m][1] in html
    print(check.imgs,'embedded images decoded, all area links and',check.hunts,'hunt rows verified.')
