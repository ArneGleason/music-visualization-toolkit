"""Reframe close wall: 1.22x to1x over61frames, small lateral drift, snap unchanged."""
from pathlib import Path
import subprocess,json
from PIL import Image
b=Path(__file__).resolve().parents[2]
src=b/'generated/substrates/clap-reveal-v001/clap-reveal.mp4'
out=b/'generated/substrates/clap-reveal-v002';out.mkdir(parents=True,exist_ok=True)
w,h=1920,1080
read=subprocess.Popen(['ffmpeg','-v','error','-i',str(src),'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],stdout=subprocess.PIPE)
write=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','pipe:0','-frames:v','87','-an','-c:v','libx264','-crf','17','-pix_fmt','yuv420p',str(out/'clap-reveal.mp4')],stdin=subprocess.PIPE)
for n in range(87):
    raw=read.stdout.read(w*h*3)
    assert len(raw)==w*h*3
    if n<65:
        t=min(1,n/60)
        # Ease out to settle just before the unchanged snap at local65.
        p=1-(1-t)**1.4
        zoom=1.22-.22*p
        cw,ch=w/zoom,h/zoom
        # Begin slightly left of center; crop recenters while widening.
        x=(w-cw)*(.30+.20*p);y=(h-ch)*.5
        im=Image.frombytes('RGB',(w,h),raw)
        raw=im.transform((w,h),Image.Transform.EXTENT,(x,y,x+cw,y+ch),Image.Resampling.BICUBIC).tobytes()
    write.stdin.write(raw)
read.stdout.close();write.stdin.close()
assert read.wait()==0 and write.wait()==0
(out/'receipt.json').write_text(json.dumps({'source':str(src.relative_to(b)),'frames':87,'fps':24,'zoomStart':1.22,'zoomEnd':1,'pullEndLocalFrame':60,'snapLocalFrame':65,'masterSnapFrame':701,'drift':'crop moves from30percent to50percent of horizontal margin; centers at full frame','method':'subpixel bicubic crop at1920x1080; no added blur or sharpening'},indent=2)+'\n')
