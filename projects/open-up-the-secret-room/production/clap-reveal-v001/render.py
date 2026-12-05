"""Retimed closed-wall hold, then 2x wide reveal on master frame701."""
from pathlib import Path
import subprocess,json
b=Path(__file__).resolve().parents[2]
src=b/'generated/kling-tests/concealment-pullout-v001/concealment-pullout-original-1080p.mp4'
out=b/'generated/substrates/clap-reveal-v001';out.mkdir(parents=True,exist_ok=True)
filt='[0:v]split=2[a][b];[a]trim=start_frame=192:end_frame=243,setpts=(PTS-STARTPTS)*65/51,fps=24,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=65,setpts=PTS-STARTPTS[c];[b]trim=start_frame=243:end_frame=287,setpts=(PTS-STARTPTS)/2,fps=24,trim=end_frame=22,setpts=PTS-STARTPTS[d];[c][d]concat=n=2:v=1:a=0[v]'
subprocess.run(['ffmpeg','-v','error','-n','-i',str(src),'-filter_complex',filt,'-map','[v]','-an','-frames:v','87','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',str(out/'clap-reveal.mp4')],check=True)
(out/'receipt.json').write_text(json.dumps({'source':str(src.relative_to(b)),'closeSource':[192,243],'closeOutputFrames':65,'wideSource':[243,287],'wideOutputFrames':22,'wideSpeed':2,'masterRevealFrame':701,'totalFrames':87},indent=2)+'\n')
