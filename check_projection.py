import json
from pathlib import Path
from project_site import projection
assert json.loads(Path('site/study.json').read_text())==projection()
print('All144 case projections match preserved numerical sources.')
