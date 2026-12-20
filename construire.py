"""Adapter la collection au modèle personnalisable SIMPLE de la COROS PACE Pro."""
import argparse,sys
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT /'assets'/sys.argv[1]
TITLE = json.loads((IMAGES/'layout.json').read_text())['name']
ROWS = json.loads((IMAGES/'layout.json').read_text())['rows']
TEMPLATE_SHA = '9fcb9c915abb3195b4632a22b94ec7ae950bdbc10aa9d5d93ed9c84b3f701fa4'
POS = ('hour_high', 'hour_low', 'minute_high', 'minute_low')


def png(image):
    buf = BytesIO()
    image.save(buf, format='PNG')
    return buf.getvalue()


def build_resolution(size, original, entries):
    prefix = f'watchface_{size}x{size}'
    def scale(n):
        return round(n * size / 466)

    def sized(name):
        with Image.open(IMAGES / f'{name}.png') as im:
            return im.convert("RGBA").resize(tuple(scale(n) for n in im.size), Image.Resampling.LANCZOS)

    def store(name, image):
        entries[f'{prefix}/{name}'] = png(image)

    with ZipFile(original) as source:
        original_config = source.read(f'{prefix}/config.txt').decode('gb18030')
    languages = re.findall(r'^\[([a-z_]+)_date_day_rect\]', original_config, re.MULTILINE)
    assert 'english' in languages and 'spanish' in languages and 'french' in languages
    previews = []
    for ambient in (False, True):
        group = 'ambient_time' if ambient else 'time'
        key = 'dim' if ambient else 'time'
        row = ROWS[key]
        digits = [sized(f'{key}-{i}') for i in range(10)]
        x,y = row['x'], row['y']
        advance,gap = row['w'],row['gap']
        positions = [scale(x + i * advance + (gap if i >= 2 else 0)) for i in range(4)]
        bg = sized('aod' if ambient else 'main')
        bg_file = 'backgroundaod.png' if ambient else 'background.png'
        cfg = {
            'background_icon_pos': '{0,0}', 'background_icon': bg_file, 'bg_color': '0x00000',
            'watchface_id': '0x00000029' if ambient else '0',
            'watchface_theme_color_off': '0', 'watchface_thmb_icon': 'thmb.png',
        }
        for i, glyph in enumerate(digits):
            store(f'{group}/{i:02}.png', glyph)
        for key, x_pos in zip(POS, positions):
            cfg[f'time_{key}_pos'] = f'{{{x_pos},{scale(y)}}}'
            cfg[f'time_{key}_font'] = group
        if not ambient:
            date = ROWS['date']
            top, bottom = date['y'],date['y']+date['h']
            left = date['x']
            right = left + 2*date['w']+date['gap']
            date_font = [sized(f'date-{i}') for i in range(10)]
            for i, glyph in enumerate(date_font):
                store(f'calendar/{i:02}.png', glyph)
            for lang in languages:
                for part, x1, x2 in [('month',left,left+36), ('day',right,right+36)]:
                    cfg[f'{lang}_date_{part}_rect'] = f'{{{scale(x1)},{scale(top)},{scale(x2)},{scale(bottom)},hcenter|vcenter}}'
                    cfg[f'{lang}_date_{part}_font'] = 'calendar'
        store(bg_file, bg.convert('RGB'))
        cfg_name = 'AODconfig.txt' if ambient else 'config.txt'
        entries[f'{prefix}/{cfg_name}'] = ''.join(f'[{k}]={v}\r\n' for k,v in cfg.items()).encode('ascii')
        preview = bg.copy()
        for digit, left in zip('1008', positions):
            preview.alpha_composite(digits[int(digit)], (left, scale(y)))
        if not ambient:
            for digit, left in zip('1203', (left,left+18,right,right+18)):
                preview.alpha_composite(date_font[int(digit)], (scale(left), scale(top)))
        previews.append(preview.convert('RGB'))
    active, asleep = previews
    thumb = 315 if size == 416 else 800
    store('thmb.png', active.resize((thumb, thumb), Image.Resampling.LANCZOS))
    custom = 1000 if size == 416 else size
    store('watchface_customize.png', active.resize((custom, custom), Image.Resampling.LANCZOS))
    return active, asleep


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slug')
    parser.add_argument('modele', type=Path)
    parser.add_argument('--sortie', type=Path, default=ROOT)
    args = parser.parse_args()
    if sha256(args.modele.read_bytes()).hexdigest() != TEMPLATE_SHA:
        raise ValueError('Le modèle fourni diffère du modèle PACE Pro SIMPLE de référence')
    qa = args.sortie / 'qa'
    qa.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.modele) as z:
        info = json.loads(z.read('info.json'))
    assert info['o_template_id'] == 2609181 and info['o_diy_version'] == 1
    info['m_name'] = TITLE
    info['o_author'] = 'Norulab'
    entries = {'info.json': json.dumps(info, ensure_ascii=False, separators=(',', ':')).encode()}
    for size in (416, 800):
        active, ambient = build_resolution(size, args.modele, entries)
        if size == 416:
            active.save(qa / 'actif.png')
            ambient.save(qa / 'veille.png')
        else:
            entries['watchface_customize.png'] = png(active.resize((1000, 1000), Image.Resampling.LANCZOS))
    target = args.sortie / 'pace-pro.dat'
    with ZipFile(target, 'w') as archive:
        for name, body in sorted(entries.items()):
            header = ZipInfo(name, (2026, 12, 3, 0, 0, 0))
            header.external_attr = 0o100644 << 16
            archive.writestr(header, body, compress_type=ZIP_DEFLATED, compresslevel=9)
    print(target.name, len(entries), sha256(target.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
