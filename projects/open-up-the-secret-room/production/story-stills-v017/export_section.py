"""Export the choice and escape review with its original song-relative timing."""
import json
from pathlib import Path
import subprocess

BASE=Path(__file__).resolve().parents[2]
START,END,FPS=3673,4683,24
source=BASE/'generated/wip/previews/story-stills/v017/Secret-Room-story-stills-v017.mp4'
out=BASE/'generated/wip/previews/choice-escape/v001'
out.mkdir(parents=True,exist_ok=True)
movie=out/'Secret-Room-choice-escape-v001.mp4'
subprocess.run(['ffmpeg','-v','error','-n','-i',str(source),'-filter_complex',
    f'[0:v]trim=start_frame={START}:end_frame={END},setpts=PTS-STARTPTS[v];'
    f'[0:a]atrim=start={START/FPS}:end={END/FPS},asetpts=PTS-STARTPTS[a]',
    '-map','[v]','-map','[a]','-frames:v',str(END-START),'-r',str(FPS),
    '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','256k','-movflags','+faststart',str(movie)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
    'stream=codec_type,nb_frames,r_frame_rate:format=duration','-of','json',str(movie)]))
v=next(x for x in probe['streams'] if x['codec_type']=='video')
assert int(v['nb_frames'])==END-START and v['r_frame_rate']=='24/1'
assert any(x['codec_type']=='audio' for x in probe['streams'])
(out/'receipt.json').write_text(json.dumps(dict(source=str(source.relative_to(BASE)),
    startFrame=START,endFrameExclusive=END,frames=END-START,fps=FPS,probe=probe),indent=2)+'\n')
(out/'.disposable').write_text('Reproduce from retained stills, original takes and v017 shotlist:\n'
    './.venv/bin/python3 projects/open-up-the-secret-room/production/render_story_stills.py --version 17 --shotlist projects/open-up-the-secret-room/production/story-stills-v017/shotlist.json\n'
    'Then export (both commands expect their output movie not to exist):\n'
    './.venv/bin/python3 projects/open-up-the-secret-room/production/story-stills-v017/export_section.py\n')
print(movie)
