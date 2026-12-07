"""Reproduce shot40's hue-preserving night grade; run from repository root."""
from pathlib import Path
import math
p=Path(__file__).resolve().parent
size=33
with (p/'shot40-night.cube').open('w') as f:
 f.write('TITLE "Shot40 night - proportional chroma"\nLUT_3D_SIZE 33\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
 for b in range(size):
  for g in range(size):
   for r in range(size):
    rgb=[r/(size-1),g/(size-1),b/(size-1)]
    y=sum(c*w for c,w in zip(rgb,[.2126,.7152,.0722]))
    reduction=28/219*math.sin(math.pi*min(1,y*219/170)) if y*219<170 else 0
    scale=max(0,y-reduction)/y if y else 1
    f.write(' '.join(f'{c*scale:.7f}' for c in rgb)+'\n')
