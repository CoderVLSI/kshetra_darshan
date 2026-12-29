"""Measure horizontal spans for mesh traces from local research references.

The Koch spans are from the first printed reading on p. 781 of the 1840
Journal of the Asiatic Society of Bengal, vol. IX part II. The Ahom spans
record visible strokes on the left stone only in IITG TH-2265, fig. 19a.
No new letters are interpolated. The old lettering is the object of study.
"""
from pathlib import Path
import numpy as np
import pymupdf
from PIL import Image

root = Path(__file__).resolve().parents[2]
refs = root / 'output/review'


def record(name, pixels):
    height, width = pixels.shape
    rows = [f"{width} {height}"]
    for line in pixels:
        edges = np.flatnonzero(np.diff(np.pad(line, 1)))
        rows.append(" ".join(str(n) for n in edges) or "-")
    (root / 'blender/references' / (name + '.spans')).write_text(
        "\n".join(rows) + "\n", encoding='ascii')


doc = pymupdf.open(refs/'jasb1840.pdf')
rect = pymupdf.Rect(84, 170, 286, 381)
page = doc[178].get_pixmap(matrix=pymupdf.Matrix(3,3), clip=rect, colorspace=pymupdf.csGRAY)
letters = np.frombuffer(page.samples, np.uint8).reshape(page.height, page.width)
record("kamakhya_koch_edition", letters < 144)

# The survey shows a dark, narrow upright stone. Only measure the pale
# incisions within the lettering field. Ignore the worn rim and the flash.
stone = np.array(Image.open(refs/'plate_97_1.jpg'), dtype=float)[:,:,:3].mean(axis=2)
field = stone[13:611,24:391]
base = np.mean([np.roll(field,(a,b),axis=(0,1)) for a in (-5,0,5)
                for b in (-6,0,6) if a or b],axis=0)
mask = field-base > 21
mask[:90,:130] = mask[:90,232:] = False
mask[40:90] = False
mask[:2] = mask[-2:] = False
mask[:, :2] = mask[:, -2:] = False
nearby = sum(np.roll(mask,(a,b),axis=(0,1)).astype(int) for a in (-1,0,1)
             for b in (-1,0,1) if a or b)
record("kamakhya_ahom_trace", mask & (nearby > 1))
