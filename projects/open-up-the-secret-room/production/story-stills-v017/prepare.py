"""Append approved choice/release inserts and clearly provisional escape cards."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
ROOT = BASE.parents[1]


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def main():
    source = BASE / 'shots/shotlist.json'
    if (HERE / 'previous-shotlist.json').exists():
        raise ValueError('Already applied; use frozen shotlist to render.')
    previous = json.loads(source.read_text())
    assert previous['totalFrames'] == 3840 and len(previous['shots']) == 45
    save(HERE / 'previous-shotlist.json', previous)
    images = {int(x['label'].split()[-1]): x['path'] for x in json.loads((BASE / 'production/image-index.json').read_text())['images']}
    rows = [
        (230, 'line-041:start', 3840, 3908, 'Taffy pleads for a way out', 'Taffy appeals to Harper; she hesitates, then recalls the available entrance override.'),
        (232, '94.3.146', 3908, 4010, 'The cost of opening the entrance', 'Harper sees the outside scanner and intact concealment. She deliberately cancels the usable override.'),
        (234, 'line-042:end', 4010, 4151, 'A painful refusal', 'Harper withdraws and shakes her head. Taffy pleads, exasperated and near tears; she is torn but holds her conviction.'),
        (235, 'line-043:start', 4151, 4191, 'The historian decides to help', 'Seeing their distress, he lowers the story tile and reaches decisively toward his control pad.'),
        (236, 'line-044:start', 4191, 4279, 'He opens an internal route', 'He selects the route. A pulse travels to the pod; three amber access gates open. Outside concealment stays active.'),
        (None, 'line-045:start', 4279, 4386, 'Their door opens', 'The holding-room iris opens. Harper and Taffy look up uncertainly. The historian appears and beckons them out.'),
        (None, 'line-047:start', 4386, 4493, 'Follow the historian', 'They follow him into a dim service passage. A substantial wider angle reveals the route ahead; the door closes behind them.'),
        (None, 'line-048:start', 4493, 4558, 'Hidden movement below', 'The three move through a sheltered passage deep beneath the rock. Local organic lights guide them; the outside remains concealed.'),
        (None, 'line-049:start', 4558, 4683, 'The survey passes overhead', 'A brief exterior view: the survey craft moves past an ordinary rock face, finding nothing. Below, their route continues toward the launch chamber.'),
    ]
    batch = dict(format='musical-anchors-v1', id='story-stills-v017', promptLock=previous['shots'][-1]['promptLock'], endAnchor='line-050:start', shots=[])
    for n, anchor, start, end, title, action in rows:
        sid = f'L14-I{n}' if n else f'L15-CARD{start}'
        shot = dict(id=sid, sceneId=sid.split('-')[0], startAnchor=anchor, title=title, description=action, reviewDirection=action, animaticTreatment='static_hold', starterApproval=bool(n), status='approved_starter_animatic_review' if n else 'provisional_story_card', actionTimes=[dict(startFrame=start, endFrameExclusive=end, text=action)])
        if n:
            shot.update(starterImage=images[n], imageLabel=f'Image {n}')
        else:
            shot['storyCard'] = True
        if n == 232:
            shot['actionTimes'] = [dict(startFrame=3908, endFrameExclusive=3978, text='Scanner threatens the entrance. Harper pauses over the usable override; concealment is intact.'), dict(startFrame=3978, endFrameExclusive=4010, text='On "I gotta sign off", she cancels. The pending control dims; the protective mesh remains.')]
        batch['shots'].append(shot)
    save(HERE / 'batch.json', batch)
    subprocess.run([sys.executable, str(ROOT / 'tools/shotplan.py'), '--project', str(BASE / 'project.json'), '--batch', str(HERE / 'batch.json'), '--merge'], check=True)
    score = json.loads(source.read_text())
    assert score['shots'][:45] == previous['shots']
    for shot, row in zip(score['shots'][45:], rows):
        assert (shot['startFrame'], shot['endFrameExclusive']) == row[2:4]
        shot['seconds'] = shot['frames'] / 24
        shot['boundaryBasis'] = dict(start=shot['startAnchor'], end=shot['end'], grid='generated/beatmap.json')
    assert len({s['promptLock'] for s in score['shots']}) == 1
    assert all(a['endFrameExclusive'] == b['startFrame'] for a, b in zip(score['shots'], score['shots'][1:]))
    score.update(totalFrames=4683, endFrameExclusive=4683, status='Choice and escape route pacing review', reviewScope='Original first45 shots preserved. Approved230/232/234/235/236 extend through2:58.29. Timed provisional cards continue through door release and concealed route to3:15.125, before launch chamber. No new generated footage.')
    save(source, score)
    save(HERE / 'shotlist.json', score)
    for name in ['timeline.json', 'lyrics.compiled.json', 'timeline-review-notes.json']:
        old = BASE / 'production/story-stills-v016' / name
        if old.exists():
            shutil.copy2(old, HERE / name)
    save(HERE / 'change.json', dict(date='2026-11-29', previousFrames=3840, totalFrames=4683, fps=24, preservedShots=45, addedShots=9, approvedImages=[230,232,234,235,236], provisionalCards=4, newFootage=False))
    lines = ['# Action timing — choice and escape', '', '| Frames | Duration | Image / card | Action |', '| --- | --- | --- | --- |']
    for n, anchor, start, end, title, action in rows:
        lines.append(f'| {start}–{end} | {(end-start)/24:.3f}s | Image {n}' + (' — ' if n else 'Provisional card — ') + f'{title} | {action} |')
    (HERE / 'action-time.md').write_text('\n'.join(lines) + '\n')
    print('v017 prepared:54 shots,4683 frames; first45 unchanged.')


if __name__ == '__main__':
    main()
