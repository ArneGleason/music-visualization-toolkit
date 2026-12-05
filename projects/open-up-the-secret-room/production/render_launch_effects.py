"""Reproducible launch-effects preview; original Kling sources remain untouched."""
import json
import math
from pathlib import Path
import subprocess

from PIL import Image, ImageFilter

BASE = Path(__file__).resolve().parents[1]
W, H, FPS = 1280, 720, 24


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def cabin(image, frame):
    # Begin at the settling-back cut; keep vibration through dissolve handles.
    amount = smooth((frame - 236) / 10) * (1 - smooth((frame - 292) / 12))
    if not amount:
        return image
    t = (frame - 236) / FPS
    kick = math.exp(-((t - 0.42) / 0.15) ** 2)
    dx = amount * (2.6 * math.sin(t * 43) + 1.5 * math.sin(t * 71))
    dy = amount * (3.2 * math.sin(t * 55) + 1.6 * math.sin(t * 89) + 4 * kick)
    zoom = 1 + 0.024 * amount
    a = 1 / zoom
    return image.transform((W, H), Image.Transform.AFFINE,
                           (a, 0, W * (1-a)/2 + dx,
                            0, a, H * (1-a)/2 + dy),
                           Image.Resampling.BICUBIC)


def exhaust(image, frame):
    # Selected entry is frame48; include the six-frame incoming dissolve handle.
    amount = smooth((frame - 38) / 8) * (1 - smooth((frame - 52) / 34))
    if not amount:
        return image
    t = frame / FPS

    def displaced(x, y):
        # Distortion is strongest below the exhaust, not over the rigid pod.
        vertical = smooth((y / H - 0.30) / 0.18)
        edge = math.sin(math.pi * x / W) ** 2 * math.sin(math.pi * y / H)
        plume = math.exp(-((x / W - 0.50) / 0.33) ** 2)
        weight = amount * vertical * edge * plume
        dx = weight * (7 * math.sin(y * 0.070 - t * 39)
                       + 3 * math.sin(y * 0.135 + x * 0.013 + t * 25))
        dy = weight * 2.5 * math.sin(x * 0.055 + y * 0.025 - t * 28)
        return (x + dx, y + dy)

    mesh = []
    for y in range(0, H, 24):
        for x in range(0, W, 32):
            right, bottom = min(x + 32, W), min(y + 24, H)
            corners = [displaced(x, y), displaced(x, bottom),
                       displaced(right, bottom), displaced(right, y)]
            mesh.append(((x, y, right, bottom), tuple(v for p in corners for v in p)))
    warped = image.transform((W, H), Image.Transform.MESH, mesh, Image.Resampling.BICUBIC)
    # A little refractive softness in the lower field; leave the pod crisp.
    mask = Image.new('L', (1, H))
    mask.putdata([round(55 * amount * smooth((y / H - 0.38) / 0.25)) for y in range(H)])
    return Image.composite(warped.filter(ImageFilter.GaussianBlur(1.4)),
                           warped, mask.resize((W, H)))


def render(source, output, effect):
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error',
        '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames,r_frame_rate',
        '-of', 'json', str(source)]))['streams'][0]
    assert probe['r_frame_rate'] == '24/1'
    count = int(probe['nb_frames'])
    decoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(source),
        '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1'], stdout=subprocess.PIPE)
    encoder = subprocess.Popen(['ffmpeg', '-v', 'error', '-n', '-f', 'rawvideo',
        '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', 'pipe:0',
        '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-pix_fmt', 'yuv420p',
        '-movflags', '+faststart', str(output)], stdin=subprocess.PIPE)
    try:
        for frame in range(count):
            raw = decoder.stdout.read(W * H * 3)
            if len(raw) != W * H * 3:
                raise RuntimeError('Short source decode')
            image = effect(Image.frombytes('RGB', (W, H), raw), frame)
            encoder.stdin.write(image.tobytes())
    finally:
        decoder.stdout.close()
        encoder.stdin.close()
    if decoder.wait() or encoder.wait():
        raise RuntimeError('Effects render failed')
    print(output, flush=True)
    return count


def main():
    output = BASE / 'generated/substrates/launch-effects-v001'
    output.mkdir(parents=True, exist_ok=True)
    receipt = []
    for name, source, effect in [
        ('cabin-shake', 'cabin-performance-v001/cabin-performance-original-1080p.mp4', cabin),
        ('pod-heat', 'pod-ascent-v001/pod-ascent-original-1080p.mp4', exhaust),
    ]:
        path = BASE / 'generated/kling-tests' / source
        target = output / f'{name}.mp4'
        count = render(path, target, effect)
        receipt.append({'source': str(path.relative_to(BASE)),
                        'output': str(target.relative_to(BASE)), 'frames': count, 'fps': FPS})
    (output / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')


if __name__ == '__main__':
    main()
