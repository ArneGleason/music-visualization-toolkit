"""Render the approved society passage from a retained shotlist snapshot."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from society_transitions import dissolve_frames, source_frames

BASE = Path(__file__).resolve().parents[1]


def run(args):
    subprocess.run(args, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', type=int, required=True)
    parser.add_argument('--shotlist', type=Path, required=True)
    parser.add_argument('--first-shot', default='L5-I156')
    parser.add_argument('--last-shot', default='L4-I155')
    parser.add_argument('--series', default='society-motion')
    args = parser.parse_args()
    score = json.loads(args.shotlist.read_text())
    fps = score['fps']
    shots = score['shots']
    first = next(i for i, s in enumerate(shots) if s['id'] == args.first_shot)
    last = next(i for i, s in enumerate(shots) if s['id'] == args.last_shot)
    assert first <= last
    shots = shots[first:last + 1]
    assert all(a['endFrameExclusive'] == b['startFrame'] for a, b in zip(shots, shots[1:]))
    count = sum(s['frames'] for s in shots)
    start = shots[0]['startFrame']
    tag = f'v{args.version:03}'
    assert args.series and all(c.isalnum() or c == '-' for c in args.series)
    out = BASE / f'generated/wip/previews/{args.series}/{tag}'
    out.mkdir(parents=True, exist_ok=True)
    movie = out / f'Secret-Room-{args.series}-{tag}.mp4'
    if movie.exists():
        raise ValueError('Preview exists; choose a new version')
    project = json.loads((BASE / 'project.json').read_text())
    master = BASE / project['sources']['audio']
    hashes = {}
    dissolves = dissolve_frames(BASE, shots, (1920, 1080))
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-n', '-f', 'rawvideo',
        '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(fps), '-i', 'pipe:0',
        '-i', str(master), '-map', '0:v:0', '-map', '1:a:0',
        '-af', f'atrim=start={start/fps}:end={(start+count)/fps},asetpts=PTS-STARTPTS',
        '-frames:v', str(count), '-t', str(count/fps), '-c:v', 'libx264',
        '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
        '-b:a', '256k', '-movflags', '+faststart', str(movie)], stdin=subprocess.PIPE)
    try:
        for shot in shots:
            assert shot['frames'] == shot['endFrameExclusive'] - shot['startFrame']
            source = BASE / (shot.get('videoSource') or shot['starterImage'])
            hashes[str(source.relative_to(BASE))] = hashlib.sha256(source.read_bytes()).hexdigest()
            for local, image in enumerate(source_frames(BASE, shot, 0, shot['frames'], (1920, 1080))):
                frame = shot['startFrame'] + local
                proc.stdin.write(dissolves.get(frame, image).tobytes())
            print(shot['id'], shot['frames'], flush=True)
    finally:
        proc.stdin.close()
    if proc.wait():
        raise RuntimeError('Render failed')
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries',
        'stream=codec_type,nb_frames,r_frame_rate,avg_frame_rate,width,height:format=duration', '-of', 'json', str(movie)], text=True))
    video = next(s for s in probe['streams'] if s['codec_type'] == 'video')
    assert int(video['nb_frames']) == count and video['r_frame_rate'] == f'{fps}/1'
    assert video['avg_frame_rate'] == video['r_frame_rate']
    assert any(s['codec_type'] == 'audio' for s in probe['streams'])
    receipt = dict(masterStartFrame=start, frames=count, fps=fps, shots=[s['id'] for s in shots],
                   dissolveFrames=sorted(dissolves), sourceHashes=hashes, masterSHA256=hashlib.sha256(master.read_bytes()).hexdigest(),
                   shotlistSHA256=hashlib.sha256(args.shotlist.read_bytes()).hexdigest(), probe=probe)
    (out / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    (out / '.disposable').write_text('Reproduce from retained originals and snapshot after removing this output:\n'
        f'./.venv/bin/python3 projects/open-up-the-secret-room/production/render_society_motion.py '
        f'--version {args.version} --shotlist {args.shotlist.resolve()} '
        f'--first-shot {args.first_shot} --last-shot {args.last_shot} --series {args.series}\n')
    print(movie)


if __name__ == '__main__':
    main()
