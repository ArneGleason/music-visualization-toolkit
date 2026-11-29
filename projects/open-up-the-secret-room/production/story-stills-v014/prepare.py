"""Extend the reviewed edit through the first Council request, on lyric anchors."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
ROOT = BASE.parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from timeline import MusicalGrid


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def main():
    source = BASE / 'shots/shotlist.json'
    if (HERE / 'previous-shotlist.json').exists():
        raise ValueError('This preparation has already been applied; use the frozen snapshot.')
    previous = json.loads(source.read_text())
    assert previous['totalFrames'] == 3113
    save(HERE / 'previous-shotlist.json', previous)
    project = json.loads((BASE / 'project.json').read_text())
    grid = MusicalGrid(json.loads((BASE / project['timing']['beatmap']).read_text()))
    compiled = json.loads((BASE / project['timing']['compiledTimeline']).read_text())
    lyrics = {x['id']: x for t in compiled['tracks'] if t['type'] == 'lyrics' for x in t['items']}
    index = {int(x['label'].split()[-1]): x['path'] for x in json.loads((BASE / 'production/image-index.json').read_text())['images']}
    lock = previous['shots'][-1]['promptLock']

    def word(line, ordinal):
        return lyrics[line]['words'][ordinal - 1]['musicalStart']

    # Start anchors are exact placed lyric phrases/words, not hand-trimmed seconds.
    rows = [
        ('L9-I192', 192, 'line-032:start', 'A little later — Harper investigates', 'Settle after the one-second time-passage wipe; Harper has already accessed the small terminal.'),
        ('L10-I194', 194, word('line-032', 2), 'A familiar entrance on the screen', 'Harper studies the entrance diagram. Hacking access is already established; no typing montage.'),
        ('L10-I31', 31, 'line-033:start', 'Recognizing the entrance', 'Brief visual recall of the exposed entrance, NOT a present-day concealment shutdown.'),
        ('L10-I195', 195, word('line-033', 3), 'A possible way out', 'Taffy joins Harper at the terminal. She quietly explains the available exit control without activating it.'),
        ('L10-I196', 196, 'line-034:start', 'What opening it would expose', 'SCREEN SIMULATION: concealment could be removed, exposing their hosts. The real entrance remains hidden.'),
        ('L10-I197', 197, 'line-035:start', 'Harper recognizes the consequence', 'Harper pauses with her hand withdrawn; Taffy looks to her. This is discovery, not the later deliberate refusal.'),
        ('L11-I200', 200, 'line-036:start', 'The historian interrupts', 'Historian alone beckons from behind. Both startle; it is unclear whether he saw the screen. No guard in this shot.'),
        ('L12-I216', 216, 'line-037:start', 'Before the Council of Three', 'Direct cut to the shared Council chamber. Historian introduces the pair; no corridor travel.'),
        ('L12-I222', 222, word('line-037', 4), 'We are still here — asking for passage', 'Harper indicates their current ochre moon, then the blue destination; Taffy hangs back. Selected trial still; pointing-arm perspective remains a second-pass concern.'),
    ]
    batch = {'format': 'musical-anchors-v1', 'id': 'story-stills-v014',
             'promptLock': lock, 'endAnchor': 'line-038:start', 'shots': []}
    for sid, image, anchor, title, direction in rows:
        batch['shots'].append(dict(id=sid, sceneId=sid.split('-')[0], startAnchor=anchor,
            title=title, description=direction, reviewDirection=direction,
            starterImage=index[image], imageLabel=f'Image {image}',
            status='animatic_still_review', animaticTreatment='static_hold'))
    save(HERE / 'batch.json', batch)
    subprocess.run([sys.executable, str(ROOT/'tools/shotplan.py'), '--project', str(BASE/'project.json'),
                    '--batch', str(HERE/'batch.json'), '--merge'], check=True)
    score = json.loads(source.read_text())
    by_id = {s['id']: s for s in score['shots']}
    # Explicitly revise the existing wide-shot direction while retaining its wipe.
    by_id['L9-I192']['reviewDirection'] = rows[0][-1]
    for item in batch['shots']:
        shot = by_id[item['id']]
        shot['seconds'] = shot['frames'] / score['fps']
        shot['boundaryBasis'] = {'start': item['startAnchor'], 'end': shot['end'], 'grid': project['timing']['beatmap']}
    by_id['L12-I216']['starterApproval'] = True
    by_id['L12-I222']['starterApproval'] = 'selected for animatic trial; arm perspective concern retained'
    score.update(totalFrames=score['endFrameExclusive'], status='Review through Council request; Image222 selected for trial',
        reviewScope='Beginning through the Council request. Existing motion and society dissolves retained; terminal discovery is a simulated possibility, not an actual shutdown. Stops before Council refusal.')
    assert score['totalFrames'] == 3495
    assert score['shots'][:34] == previous['shots'][:34]
    assert len({s['promptLock'] for s in score['shots']}) == 1
    assert all(a['endFrameExclusive'] == b['startFrame'] for a, b in zip(score['shots'], score['shots'][1:]))
    expected = [2956, 2968, 3004, 3019, 3113, 3177, 3303, 3385, 3421]
    assert [by_id[r[0]]['startFrame'] for r in rows] == expected
    for shot in score['shots']:
        assert (BASE / shot['starterImage']).exists()
        assert round(grid.sec(shot['start']) * score['fps']) == shot['startFrame']
    save(source, score)
    save(HERE / 'shotlist.json', score)
    shutil.copy2(BASE/'production/story-stills-v013/timeline.json', HERE/'timeline.json')
    save(HERE / 'lyrics.compiled.json', compiled)
    save(HERE / 'change.json', {'date':'2026-11-28', 'fps':24, 'totalFrames':3495,
        'previousTotalFrames':3113, 'previousShotsUnchanged':34, 'newShotCount':len(score['shots']),
        'status':'pending full animatic review', 'newTiming':[
            {k:by_id[r[0]][k] for k in ('id','imageLabel','startFrame','endFrameExclusive','frames','reviewDirection')} for r in rows],
        'preserved':'Existing society six-frame centered dissolves, source clips/trims, and 24-frame feathered time-passage wipe.'})
    print(f'Prepared {len(score["shots"])} shots, {score["totalFrames"]} frames.')


if __name__ == '__main__':
    main()
