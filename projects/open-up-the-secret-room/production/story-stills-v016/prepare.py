"""Replace approved Council-section starters without changing timing."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
ROOT=BASE.parents[1]


def save(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')


def main():
    source=BASE/'shots/shotlist.json'
    if (HERE/'previous-shotlist.json').exists():
        raise ValueError('Already applied; render the frozen snapshot.')
    previous=json.loads(source.read_text())
    assert previous['totalFrames']==3840 and len(previous['shots'])==45
    save(HERE/'previous-shotlist.json',previous)
    index={int(x['label'].split()[-1]):x['path'] for x in json.loads((BASE/'production/image-index.json').read_text())['images']}
    rows=[('L12-I89','L12-I225',225,'line-039:start','The Council refuses',
           'Council exchanges a look; a restrained gesture signals refusal. Current living outfits and four clear arms.'),
          ('L12-I91','L12-I226',226,'line-039:end','The decision sinks in',
           'Taffy’s hope fades; Harper understands they must remain. Hold their reaction through the echoes.'),
          ('L13-I96','L13-I228',228,'line-040:start','The historian watches unseen',
           'In his own archive, historian watches the pair on a circular live display. He pauses his work, attentive but undecided.')]
    old={s['id']:s for s in previous['shots']}
    batch=dict(format='musical-anchors-v1',id='story-stills-v016',promptLock=previous['shots'][-1]['promptLock'],endAnchor='line-041:start',shots=[])
    for prior,sid,image,anchor,title,direction in rows:
        s=old[prior]
        batch['shots'].append(dict(id=sid,sceneId=sid.split('-')[0],startAnchor=anchor,title=title,
            description=direction,reviewDirection=direction,starterImage=index[image],imageLabel=f'Image {image}',
            starterApproval=True,status='approved_starter_animatic_review',animaticTreatment='static_hold',
            actionTimes=[dict(startFrame=s['startFrame'],endFrameExclusive=s['endFrameExclusive'],text=direction)],
            replacesShot=prior))
    save(HERE/'batch.json',batch)
    subprocess.run([sys.executable,str(ROOT/'tools/shotplan.py'),'--project',str(BASE/'project.json'),'--batch',str(HERE/'batch.json'),'--merge'],check=True)
    score=json.loads(source.read_text());retired={r[0] for r in rows}
    for s in score['shots']:
        if s['id'] in retired:
            score.setdefault('supersededShots',[]).append({**s,'supersededByBatch':batch['id']})
    score['shots']=[s for s in score['shots'] if s['id'] not in retired]
    for s in score['shots'][-3:]:
        s['seconds']=s['frames']/score['fps']
        s['boundaryBasis']={'start':s['startAnchor'],'end':s['end'],'grid':'generated/beatmap.json'}
    score.update(status='Approved Council starters timed for review',reviewScope='Original edit and action-time choreography retained.225 Council response,226 pair reaction,228 historian privately watching circular display replace earlier placeholders. Stops before Harper’s deliberate choice.')
    assert score['shots'][:42]==previous['shots'][:42]
    assert [(s['startFrame'],s['endFrameExclusive']) for s in score['shots']]==[(s['startFrame'],s['endFrameExclusive']) for s in previous['shots']]
    assert len({s['promptLock'] for s in score['shots']})==1
    assert all((BASE/s['starterImage']).exists() for s in score['shots'])
    save(source,score);save(HERE/'shotlist.json',score)
    for name in ['timeline.json','lyrics.compiled.json']:
        shutil.copy2(BASE/'production/story-stills-v015'/name,HERE/name)
    notes=BASE/'production/story-stills-v015/timeline-review-notes.json'
    if notes.exists():shutil.copy2(notes,HERE/'timeline-review-notes.json')
    save(HERE/'change.json',dict(date='2026-11-29',fps=24,totalFrames=3840,shots=45,timingUnchanged=True,
        replacements=[dict(oldShot=a,newShot=b,image=c) for a,b,c,*_ in rows],
        sectionStartFrame=3019,sectionEndFrameExclusive=3840))
    print('Approved225/226/228 applied; all45 shot timings unchanged.')


if __name__=='__main__':main()
