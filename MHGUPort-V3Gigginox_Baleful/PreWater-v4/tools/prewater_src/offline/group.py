"""The V2 build only uses the ordered quest table, already read from the supplied GU archive."""
from now import *
import json
order = dict(json.loads(Path('offline/order.json').read_text(encoding='utf-8')))
