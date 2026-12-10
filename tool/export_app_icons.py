"""Esporto l'icona approvata nei formati delle piattaforme usando sips su macOS."""
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'assets/branding/shiftumc-icon.png'

def export(relative, size):
    target = ROOT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['sips', '-z', str(size), str(size), str(SOURCE), '--out', str(target)], check=True, stdout=subprocess.DEVNULL)
    return target

# Leggo i cataloghi Apple, così mantengo i nomi e le scale già previsti da Xcode.
outputs = {}
for folder in ['ios/Runner/Assets.xcassets/AppIcon.appiconset', 'macos/Runner/Assets.xcassets/AppIcon.appiconset']:
    catalog = json.loads((ROOT / folder / 'Contents.json').read_text())
    for entry in catalog['images']:
        size = round(float(entry['size'].split('x')[0]) * float(entry['scale'].removesuffix('x')))
        outputs[f"{folder}/{entry['filename']}"] = size

for density, size, foreground in [('mdpi',48,108),('hdpi',72,162),('xhdpi',96,216),('xxhdpi',144,324),('xxxhdpi',192,432)]:
    outputs[f'android/app/src/main/res/mipmap-{density}/ic_launcher.png'] = size
    outputs[f'android/app/src/main/res/mipmap-{density}/ic_launcher_foreground.png'] = foreground

outputs['web/favicon.png'] = 32
outputs['web/icons/apple-touch-icon.png'] = 180
for size in [192,512]:
    outputs[f'web/icons/Icon-{size}.png'] = size
    outputs[f'web/icons/Icon-maskable-{size}.png'] = size

for path, size in outputs.items():
    export(path, size)

# Verifico dimensioni reali e assenza di trasparenza nelle esportazioni.
for path, size in outputs.items():
    result = subprocess.run(['sips','-g','pixelWidth','-g','pixelHeight','-g','hasAlpha',str(ROOT/path)],check=True,capture_output=True,text=True).stdout
    assert f'pixelWidth: {size}' in result and f'pixelHeight: {size}' in result, path
    assert 'hasAlpha: no' in result, path
print(f'Esportate e verificate {len(outputs)} icone.')
