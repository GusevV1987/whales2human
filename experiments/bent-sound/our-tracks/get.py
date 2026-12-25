"""Fetch the seven public tables into data/ and compare their SHA-256."""
import hashlib, pathlib, urllib.request
TABLES = [
    ('b-whales.csv', 'https://raw.githubusercontent.com/GusevV1987/whales2human/eb055f190b1d946341768f93a14ca70ae53d49d3/experiments/adeon/from-sound/tables/base/whales.csv',
     '0655f8fce9951df0c34ffbef4453fbc721b33121bcbf1e097d060b1f013c52a8'),
    ('b-pairs.csv', 'https://raw.githubusercontent.com/GusevV1987/whales2human/eb055f190b1d946341768f93a14ca70ae53d49d3/experiments/adeon/from-sound/tables/base/pairs.csv',
     '419b039a1f052cd9a50b9ca01a2fd516839c96aaee92947ba598723c23c8909b'),
    ('b-windows.csv.gz', 'https://raw.githubusercontent.com/GusevV1987/whales2human/eb055f190b1d946341768f93a14ca70ae53d49d3/experiments/adeon/from-sound/tables/base/windows.csv.gz',
     '175436a62026b16110b13b379ba832ec2a78ad2c05f0623a7414e8968b5d0a4c'),
    ('e-whales.csv.gz', 'https://raw.githubusercontent.com/DenisSergeevitch/whales2human/f0ff9092889b5eaaa2ecbcbf5f8bac681485d139/experiments/depth-elsewhere/from-sound/whales.csv.gz',
     '3f699dabcad02207e595a00a67ec12ceb61891de369973bdfbd4a9c933a34ac2'),
    ('e-wil532.csv.gz', 'https://raw.githubusercontent.com/DenisSergeevitch/whales2human/f0ff9092889b5eaaa2ecbcbf5f8bac681485d139/experiments/depth-elsewhere/from-sound/two-verticals/whales-wil532.csv.gz',
     '0bd3d876fb85b3b3c6c15eeeb2c9a5f9e43812352f67c3f0d7d4c5b8fa92ba8e'),
    ('t-escarpment.csv', 'https://raw.githubusercontent.com/DenisSergeevitch/whales2human/8cdbe90245939dd6fd953a0a3df11898bbe690e6/experiments/bent-sound/escarpment.csv',
     '700e846c9757e4e7a3af2884b6d2e3c52f62606af50407c73673de366ada96b1'),
    ('t-elsewhere.csv', 'https://raw.githubusercontent.com/DenisSergeevitch/whales2human/8cdbe90245939dd6fd953a0a3df11898bbe690e6/experiments/bent-sound/elsewhere.csv',
     'e293f28e50e9beec064a07ebfb4b82550a8c2b7ae0b7017789898e6d857442bd'),
]
out = pathlib.Path(__file__).resolve().parent / 'data'
out.mkdir(exist_ok=True)
for name, address, sha in TABLES:
    data = urllib.request.urlopen(address, timeout=60).read()
    assert hashlib.sha256(data).hexdigest() == sha, name
    (out / name).write_bytes(data)
    print('fetched', name)
