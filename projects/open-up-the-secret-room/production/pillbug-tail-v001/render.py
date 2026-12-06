"""Extend only unused crawling handle: source78–96 becomes24frames."""
from pathlib import Path
import subprocess
p=Path(__file__).resolve().parents[2]
s=p/'generated/kling-tests/pill-bug-unrolling-v001/pill-bug-unrolling-original-1080p.mp4'
o=p/'generated/substrates/pillbug-tail-v001/pillbug-tail.mp4'
o.parent.mkdir(parents=True,exist_ok=True)
f='[0:v]split[a][b];[a]trim=start_frame=0:end_frame=78,setpts=PTS-STARTPTS[a0];[b]trim=start_frame=78:end_frame=97,setpts=(PTS-STARTPTS)*24/19,fps=24,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=24[b0];[a0][b0]concat=n=2:v=1:a=0[v]'
subprocess.run(['ffmpeg','-v','error','-n','-i',str(s),'-filter_complex',f,'-map','[v]','-frames:v','102','-r','24','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',str(o)],check=True)
