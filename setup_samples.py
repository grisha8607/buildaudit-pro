"""Fetch the two public portfolio workbooks once and verify their Git blob IDs."""
from pathlib import Path
from hashlib import sha1
from urllib.request import urlopen
import os

ROOT = Path(__file__).resolve().parent
SAMPLES = {
    'us/PRIME-280-R03.xlsx': '258476efca03245ec75d812433a88df56e4d8a01',
    'eu/AURELIA-840-R03.xlsx': 'bb1642725a218b16b9ce485bd24a5b9ec5aa7f40',
}

def prepare():
    os.chdir(ROOT)
    for path, expected in SAMPLES.items():
        local = ROOT / Path(path).name
        if local.exists():
            data = local.read_bytes()
        else:
            url = 'https://raw.githubusercontent.com/grisha8607/grisha8607/main/construction-estimating/' + path
            with urlopen(url, timeout=30) as response:
                data = response.read(5000000)
        if sha1(b'blob %d\0' % len(data) + data).hexdigest() != expected:
            raise ValueError(f'Unexpected workbook contents: {local.name}. Check the portfolio revision.')
        if not local.exists():
            local.write_bytes(data)
    import build

if __name__ == '__main__':
    prepare()
