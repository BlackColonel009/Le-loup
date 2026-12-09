"""Convert only the screenshots produced by the two-player Unity test."""
import sys
from pathlib import Path
from PIL import Image

source, target = map(Path, sys.argv[1:3])
for path in source.glob('*.ppm'):
    with Image.open(path) as image:
        image.save(target / (path.stem + '.png'))
