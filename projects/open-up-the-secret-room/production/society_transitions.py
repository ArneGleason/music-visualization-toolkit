"""Dissolves and feathered wipes from retained handles, without moving cuts."""
import json
import math
import subprocess
from PIL import Image, ImageOps


def video_filters(base, shot):
    filters = list(shot.get('videoFilters', []))
    if shot.get('colorGradeLut'):
        filters.append(f"lut3d=file='{base / shot['colorGradeLut']}'")
    return filters


def source_frames(base, shot, offset, count, size):
    """Yield a local shot window; hold only handles outside the source clip."""
    if not shot.get('videoSource'):
        still = ImageOps.fit(Image.open(base / shot['starterImage']).convert('RGB'), size)
        for _ in range(count):
            yield still
        return
    source = base / shot['videoSource']
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams',
        'v:0', '-show_entries', 'stream=nb_frames', '-of', 'json', str(source)]))
    total = int(probe['streams'][0]['nb_frames'])
    edit = shot['videoEdit']
    reverse = edit.get('reverse', False)
    source_count = edit.get('sourceFrames', shot['frames'])
    if source_count != shot['frames']:
        # Match the renderer's retiming before selecting transition frames.
        # Forward takes retain their later source handles; negative handles
        # hold the first frame when the selected take starts at frame zero.
        first = edit['sourceInFrame']
        filters = [f'trim=start_frame={first}']
        if reverse:
            filters = [f'trim=start_frame={first}:end_frame={first + source_count}', 'reverse']
        filters += ['setpts=PTS-STARTPTS',
                    f'setpts=PTS*{shot["frames"]}/{source_count}', 'fps=24',
                    'tpad=stop_mode=clone:stop_duration=2']
        indices = [max(0, n) for n in range(offset, offset + count)]
        lo, hi = min(indices), max(indices)
        filters += [f'trim=start_frame={lo}:end_frame={hi + 1}', 'setpts=PTS-STARTPTS',
                    f'scale={size[0]}:{size[1]}', 'setsar=1']
        filters += video_filters(base, shot)
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(source),
            '-vf', ','.join(filters), '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1'])
        stride = size[0] * size[1] * 3
        assert len(raw) == (hi - lo + 1) * stride, 'Short retimed transition decode'
        for n in indices:
            start = (n - lo) * stride
            yield Image.frombytes('RGB', size, raw[start:start + stride])
        return
    indices = [edit['sourceInFrame'] + (shot['frames'] - 1 - n if reverse else n)
               for n in range(offset, offset + count)]
    indices = [max(0, min(total - 1, n)) for n in indices]
    lo, hi = min(indices), max(indices)
    filters = [f'trim=start_frame={lo}:end_frame={hi + 1}']
    if reverse:
        filters.append('reverse')
    filters += ['setpts=PTS-STARTPTS',
                f'scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase',
                f'crop={size[0]}:{size[1]}', 'setsar=1']
    filters += video_filters(base, shot)
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(source), '-vf',
        ','.join(filters), '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1'], stdout=subprocess.PIPE)
    last_index, image = None, None
    try:
        for index in indices:
            if index != last_index:
                raw = proc.stdout.read(size[0] * size[1] * 3)
                if len(raw) != size[0] * size[1] * 3:
                    raise RuntimeError(f'Short decode: {source}')
                image = Image.frombytes('RGB', size, raw)
                last_index = index
            yield image
    finally:
        proc.stdout.close()
        if proc.wait():
            raise RuntimeError(f'Decode failed: {source}')


def dissolve_frames(base, shots, size):
    """Return transition frames; an end-aligned dissolve completes at the cut."""
    result = {}
    for outgoing, incoming in zip(shots, shots[1:]):
        transition = incoming.get('transitionIn', {})
        if not transition:
            continue
        assert transition['type'] in ('dissolve', 'feathered_wipe', 'feathered_iris')
        count = transition['frames']
        assert isinstance(count, int) and count > 0 and count % 2 == 0
        alignment = transition.get('alignment', 'center')
        assert alignment in ('center', 'start', 'end')
        before = {'center': count // 2, 'start': 0, 'end': count}[alignment]
        boundary = incoming['startFrame']
        assert outgoing['endFrameExclusive'] == boundary
        assert outgoing['frames'] >= before and incoming['frames'] >= count - before
        left = list(source_frames(base, outgoing, outgoing['frames'] - before, count, size))
        right = list(source_frames(base, incoming, -before, count, size))
        for j, (a, b) in enumerate(zip(left, right)):
            frame = boundary - before + j
            assert frame not in result, 'Overlapping transitions'
            progress = (j + 0.5) / count
            if transition['type'] == 'dissolve':
                result[frame] = Image.blend(a, b, progress)
            elif transition['type'] == 'feathered_iris':
                direction = transition.get('direction', 'center-out')
                assert direction in ('center-out', 'edges-in')
                fraction = transition['featherFraction']
                assert 0 < fraction <= 1
                width, height = size
                radius = math.hypot(width / 2, height / 2)
                band = radius * fraction
                radial_progress = progress if direction == 'center-out' else 1 - progress
                edge = -band / 2 + radial_progress * (radius + band)
                values = bytearray(width * height)
                for y in range(height):
                    for x in range(width):
                        distance = math.hypot(x + 0.5 - width / 2,
                                              y + 0.5 - height / 2)
                        alpha = max(0, min(1, 0.5 + (edge - distance) / band))
                        alpha = alpha * alpha * (3 - 2 * alpha)
                        if direction == 'edges-in':
                            alpha = 1 - alpha
                        values[y * width + x] = round(alpha * 255)
                mask = Image.frombytes('L', size, bytes(values))
                result[frame] = Image.composite(b, a, mask)
            else:
                assert transition['direction'] in ('left-to-right', 'right-to-left')
                fraction = transition['featherFraction']
                assert 0 < fraction <= 1
                width, height = size
                band = width * fraction
                edge = -band / 2 + progress * (width + band)
                row = []
                for x in range(width):
                    position = x + 0.5
                    if transition['direction'] == 'right-to-left':
                        position = width - position
                    alpha = max(0, min(1, 0.5 + (edge - position) / band))
                    alpha = alpha * alpha * (3 - 2 * alpha)
                    row.append(round(alpha * 255))
                mask = Image.frombytes('L', (width, 1), bytes(row)).resize(
                    size, Image.Resampling.NEAREST)
                result[frame] = Image.composite(b, a, mask)
    return result
