import json,subprocess
from pathlib import Path
import numpy as np
p=Path('projects/open-up-the-secret-room');d=json.loads((p/'shots/shotlist.json').read_text());v=p/'production/story-stills-v074';v.mkdir(exist_ok=True)
# Corresponding material regions from the inspected source frames; exclude organic lamps.
regions={40:{'wall':(.60,.04,.72,.26),'taffy_tunic':(.08,.46,.22,.73),'harper_scarf':(.37,.40,.53,.57)},41:{'wall':(.02,.05,.15,.15),'taffy_tunic':(.15,.40,.21,.51),'harper_scarf':(.35,.26,.39,.32)}}
report={}
for n,frame in [(40,40),(41,48)]:
 s=d['shots'][n-1];filters=[f'select=eq(n\\,{frame})']+([f"lut3d=file='{p / s['colorGradeLut']}'"] if s.get('colorGradeLut') else s.get('videoFilters',[]))+['scale=640:360','format=rgb24'];raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(p/s['videoSource']),'-vf',','.join(filters),'-frames:v','1','-f','rawvideo','pipe:1']);a=np.frombuffer(raw,np.uint8).reshape(360,640,3)/255
 report[n]={}
 for key,(x1,y1,x2,y2) in regions[n].items():
  z=a[int(y1*360):int(y2*360),int(x1*640):int(x2*640)].reshape(-1,3);mx=z.max(1);mn=z.min(1);sat=(mx-mn)/np.maximum(mx,1e-6)
  report[n][key]={'median_rgb':np.median(z,axis=0).round(4).tolist(),'median_hsv_saturation':round(float(np.median(sat)),4)}
(v/'corrected-color-samples.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
