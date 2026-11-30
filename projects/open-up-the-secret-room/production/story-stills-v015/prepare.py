"""Realign the Council passage and preserve frame-anchored acting cues."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
ROOT = BASE.parents[1]


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def main():
    source = BASE / 'shots/shotlist.json'
    if (HERE / 'previous-shotlist.json').exists():
        raise ValueError('Already prepared; use frozen snapshot to render.')
    previous = json.loads(source.read_text())
    assert previous['totalFrames'] == 3495
    save(HERE / 'previous-shotlist.json', previous)
    project = json.loads((BASE / 'project.json').read_text())
    compiled = json.loads((BASE / project['timing']['compiledTimeline']).read_text())
    lyrics = {a['id']: a for t in compiled['tracks'] if t['type'] == 'lyrics' for a in t['items']}
    index = {int(a['label'].split()[-1]): a['path'] for a in json.loads((BASE / 'production/image-index.json').read_text())['images']}
    lock = previous['shots'][-1]['promptLock']

    def phase(start, end, text):
        return dict(startFrame=start, endFrameExclusive=end, text=text)

    rows = [
        dict(id='L11-I200', image=200, startAnchor='line-035:start',
             title='Absorbed, then interrupted — one continuous shot',
             reviewDirection='0–2.42s absorbed at terminal; 2.42–5.25s pull back to historian and startled turn. Reverse-generation plan from200; still represents ending pose, not animated footage.',
             actionTimes=[phase(3177,3235,'Tight on pair absorbed in terminal. Cloak remains active. Still200 shows the planned END pose.'),
                          phase(3235,3303,'SAME SHOT: pull back, reveal historian beckoning; pair turn startled. End in this pose.')],
             generationPlan='Generate forward from200: push in while pair return attention to screen; historian lowers hand. Reverse finished take. Keep historian planted and speech minimal.'),
        dict(id='L12-I216', image=216, startAnchor='line-036:start',
             title='Council of Three — establish the chamber',
             reviewDirection='Establish all Three, their circular seating and shared display for4.92s. Historian presents the pair; councillors invite an explanation.',
             actionTimes=[phase(3303,3385,'Establish the Council room, all Three and circular display. Historian introduces the visitors.'),
                          phase(3385,3421,'SAME SHOT: the Three attend to the pair; an inviting gesture asks why they are here.')]),
        dict(id='L12-I223', image=223, startAnchor=lyrics['line-037']['words'][3]['musicalStart'],
             title='Harper explains; Taffy wishes — one continuous shot',
             reviewDirection='Harper indicates current moon, then yields to Taffy, who eagerly indicates blue destination. No cut between speakers;224 is acting reference only.',
             actionReferenceImage=index[224],
             actionTimes=[phase(3421,3495,'Harper explains and indicates their current moon. Taffy listens, ready to contribute.'),
                          phase(3495,3533,'SAME SHOT: Taffy eagerly indicates the blue destination; Harper turns to listen. No cut to224.')]),
        dict(id='L12-I89', image=89, startAnchor='line-039:start',
             title='Council assessment — earlier design placeholder',
             reviewDirection='Reverse to councillors: a brief exchanged look and measured refusal. Earlier89 stages the beat; living costumes need the approved209/210 references.',
             continuityStatus='Earlier story-pass placeholder; superseded Council costumes, not generation-ready.',
             actionTimes=[phase(3533,3576,'Council exchanges a look; a restrained gesture signals refusal. Earlier costume design is a placeholder.')]),
        dict(id='L12-I91', image=91, startAnchor='line-039:end',
             title='The decision lands — earlier reaction placeholder',
             reviewDirection='On the echoes, Taffy loses hope and Harper understands they must stay. Hold their reaction; no extra exposition. Earlier91 is a staging placeholder.',
             continuityStatus='Earlier story-pass character/room treatment; review before final generation.',
             actionTimes=[phase(3576,3673,'Taffy’s hope fades. Harper understands they must remain. Hold the reaction through the echoes.')]),
        dict(id='L13-I96', image=96, startAnchor='line-040:start',
             title='Back out of sight — earlier return placeholder',
             reviewDirection='Return to holding room. They remain confined to protect the hidden world. Earlier96 stages the return; do not imply the final moral choice has happened.',
             continuityStatus='Earlier escort/room staging placeholder; current historian/character continuity needs review.',
             actionTimes=[phase(3673,3840,'They are taken back to the holding room, kept out of sight. The later choice at the terminal is still ahead.')]),
    ]
    batch = dict(format='musical-anchors-v1', id='story-stills-v015', promptLock=lock,
                 endAnchor='line-041:start', shots=[])
    for row in rows:
        item=copy.deepcopy(row)
        number=item.pop('image')
        item.update(sceneId=item['id'].split('-')[0], starterImage=index[number],
                    imageLabel=f'Image {number}', description=item['reviewDirection'],
                    status='animatic_still_review', animaticTreatment='static_hold')
        batch['shots'].append(item)
    save(HERE / 'batch.json', batch)
    subprocess.run([sys.executable, str(ROOT/'tools/shotplan.py'), '--project', str(BASE/'project.json'),
                    '--batch', str(HERE/'batch.json'), '--merge'], check=True)
    score=json.loads(source.read_text())
    retired={'L10-I197','L12-I222'}
    for shot in score['shots']:
        if shot['id'] in retired:
            score.setdefault('supersededShots', []).append({**shot, 'supersededByBatch':batch['id']})
    score['shots']=[s for s in score['shots'] if s['id'] not in retired]
    by_id={s['id']:s for s in score['shots']}
    # The user explicitly requested these creative changes; retain earlier versions.
    old={s['id']:s for s in previous['shots']}
    for item in batch['shots']:
        shot=by_id[item['id']]
        if item['id'] in old:
            shot.setdefault('directionHistory', []).append({'supersededByBatch':batch['id'], **copy.deepcopy(old[item['id']])})
        shot.update(copy.deepcopy(item))
        shot['seconds']=shot['frames']/24
        shot['boundaryBasis']={'start':item['startAnchor'],'end':shot['end'],'grid':project['timing']['beatmap']}
        assert shot['actionTimes'][0]['startFrame']==shot['startFrame']
        assert shot['actionTimes'][-1]['endFrameExclusive']==shot['endFrameExclusive']
        assert all(a['endFrameExclusive']==b['startFrame'] for a,b in zip(shot['actionTimes'],shot['actionTimes'][1:]))
    by_id['L12-I223']['starterApproval']=True
    by_id['L11-I200']['starterApproval']=True
    score.update(totalFrames=3840, status='Council action-time review',
                 reviewScope='Earlier opening retained. Reworked terminal interruption, longer Council establishment, continuous Harper-to-Taffy handoff, refusal and return.89/91/96 are earlier-art placeholders. Action time describes planned motion over static stills.')
    assert score['endFrameExclusive']==3840
    assert score['shots'][:39]==previous['shots'][:39]
    assert len(score['shots'])==45
    assert all(a['endFrameExclusive']==b['startFrame'] for a,b in zip(score['shots'],score['shots'][1:]))
    assert len({s['promptLock'] for s in score['shots']})==1
    assert all((BASE/s['starterImage']).exists() for s in score['shots'])
    save(source,score);save(HERE/'shotlist.json',score)
    shutil.copy2(BASE/'production/story-stills-v014/timeline.json',HERE/'timeline.json')
    save(HERE/'lyrics.compiled.json',compiled)
    notes=BASE/'production/story-stills-v014/timeline-review-notes.json'
    if notes.exists():shutil.copy2(notes,HERE/'timeline-review-notes.json')
    save(HERE/'change.json',dict(date='2026-11-29',previousTotalFrames=3495,totalFrames=3840,
        fps=24,previousShotsUnchanged=39,shots=45,retiredShots=sorted(retired),
        preserved='All earlier media, trims, six-frame society dissolves and24-frame wipe.',
        reviewSection=dict(startFrame=3019,endFrameExclusive=3840),
        actionTimes=[{k:s[k] for k in ('id','imageLabel','startFrame','endFrameExclusive','actionTimes')} for s in score['shots'][39:]]))
    print('Prepared45 shots,3840frames; section3019–3840.')


if __name__=='__main__':main()
