"""Finalize the browser film and check the streams, duration and audio in each act."""
from array import array
from pathlib import Path
import hashlib
import math
import re
import subprocess
import sys

import imageio_ffmpeg

out=Path(sys.argv[1])
source, target = out/"flight.webm", out/"flight.mp4"
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ffmpeg,"-nostdin","-hide_banner","-loglevel","error","-y","-i",str(source),"-map","0:v:0","-map","0:a:0",
                "-c:v","libx264","-preset","fast","-crf","22","-threads","3","-pix_fmt","yuv420p","-r","30",
                "-c:a","aac","-b:a","144k","-movflags","+faststart",str(target)],check=True)
technical=subprocess.run([ffmpeg,"-nostdin","-hide_banner","-i",str(target)],capture_output=True).stderr.decode(errors="replace")
for line in technical.splitlines():
    if any(word in line for word in ["Duration:","Video:","Audio:"]): print(line.strip())
assert all(token in technical for token in ["Video: h264","1440x810","Audio: aac","stereo"])
duration=re.search(r"Duration: (\d+):(\d+):([\d.]+)",technical)
seconds=int(duration[1])*3600+int(duration[2])*60+float(duration[3])
assert 81.6 <= seconds <= 87, seconds
for start in (2,25,38,50,60,69,78):
    raw=subprocess.check_output([ffmpeg,"-nostdin","-loglevel","error","-ss",str(start),"-i",str(target),"-t","1","-map","0:a:0",
                                 "-f","f32le","-acodec","pcm_f32le","-ar","8000","-"])
    samples=array("f");samples.frombytes(raw)
    channels=[math.sqrt(sum(x*x for x in samples[i::2])/len(samples[i::2])) for i in (0,1)]
    assert min(channels)>.008 and max(channels)<.55, (start,channels)
    print("Stereo RMS",start,channels)
print("Movie bytes",target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
