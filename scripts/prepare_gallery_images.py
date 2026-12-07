#!/usr/bin/env python3
"""Convert a folder of photos to numbered, web-ready PNGs.

Install: python3 -m pip install Pillow pillow-heif
"""
import argparse
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote

from PIL import Image, ImageOps
try:
    from pillow_heif import register_heif_opener
except ImportError:
    register_heif_opener = None
else:
    register_heif_opener()
EXTENSIONS = {'.jpg', '.jpeg', '.png', '.heic', '.heif', '.webp', '.tif', '.tiff', '.bmp'}


def natural_key(path):
    return (tuple(int(s) if s.isdigit() else s.casefold()
                  for s in re.split(r'(\d+)', path.name)), path.name)


def prepare(source, prefix, output, max_size, url_base):
    if not source.is_dir():
        raise ValueError(f'Input folder does not exist: {source}')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', prefix):
        raise ValueError('Prefix must contain only letters, numbers, hyphens or underscores, and start with a letter or number.')
    if source.resolve() == output.resolve():
        raise ValueError('Use a different output folder to protect your original files.')
    photos = sorted((p for p in source.iterdir()
                     if p.is_file() and not p.name.startswith('.')
                     and p.suffix.lower() in EXTENSIONS), key=natural_key)
    if not photos:
        raise ValueError(f'No supported images found in {source}')
    if register_heif_opener is None and any(p.suffix.lower() in {'.heic', '.heif'} for p in photos):
        raise ValueError('HEIC/HEIF files require pillow-heif. Install with: python3 -m pip install pillow-heif')
    if max_size < 1:
        raise ValueError('--max-size must be positive.')
    width = max(2, len(str(len(photos))))
    names = [f'{prefix}-photo-{i:0{width}d}.png' for i in range(1, len(photos) + 1)]
    output.mkdir(parents=True, exist_ok=True)
    # Refuse to mix a new gallery with old numbered outputs.
    existing = [p for p in output.iterdir()
                if re.fullmatch(re.escape(prefix) + r'-photo-\d+\.png', p.name, re.IGNORECASE)]
    if existing:
        raise ValueError(f'Numbered files for {prefix} already exist in {output}. Use a new output folder or move the previous generated files first.')
    # Convert every photo before publishing any of the outputs.
    with TemporaryDirectory(prefix='.gallery-', dir=output) as tmp:
        staging = Path(tmp)
        for photo, name in zip(photos, names):
            try:
                with Image.open(photo) as original:
                    im = ImageOps.exif_transpose(original)
                    has_alpha = 'A' in im.getbands() or 'transparency' in im.info
                    im = im.convert('RGBA' if has_alpha else 'RGB')
                    im.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                    # Rebuild the pixel image to omit EXIF, GPS and other source metadata.
                    clean = Image.new(im.mode, im.size)
                    clean.paste(im)
                    target = staging / name
                    clean.save(target, format='PNG', optimize=True)
                    print(f'{photo.name} -> {name} | {clean.width}x{clean.height} | {target.stat().st_size / 1024:.0f} KiB', file=sys.stderr)
            except Exception as exc:
                raise RuntimeError(f'Cannot convert {photo.name}: {exc}') from exc
        for name in names:
            # Exclusive creation avoids accidentally replacing an existing file.
            with (output / name).open('xb') as dest:
                dest.write((staging / name).read_bytes())
    base = url_base.rstrip('/')
    gallery_url = '|'.join(f'{base}/{quote(name)}' if base else quote(name) for name in names)
    print(f'\nSaved {len(names)} images in: {output}', file=sys.stderr)
    print('gallery_image_urls (copy the following line):', file=sys.stderr)
    print(gallery_url)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path, help='Folder containing original photos')
    parser.add_argument('prefix', help='Gallery prefix, e.g. EVT-000014')
    parser.add_argument('--output', type=Path, help='Output folder (default: PATH/website-ready)')
    parser.add_argument('--max-size', type=int, default=1600, help='Maximum width or height in pixels (default: 1600)')
    parser.add_argument('--url-base', help='Website URL folder (default: assets/event-photos/PREFIX). Use an empty string for filenames only.')
    args = parser.parse_args()
    source = args.path.expanduser().resolve()
    output = args.output.expanduser().resolve() if args.output is not None else source / 'website-ready'
    url_base = args.url_base if args.url_base is not None else f'assets/event-photos/{args.prefix}'
    try:
        prepare(source, args.prefix, output, args.max_size, url_base)
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f'Error: {exc}\n')


if __name__ == '__main__':
    main()
