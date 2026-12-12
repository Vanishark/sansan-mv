"""Time-accurate GL render to an FFmpeg pipe, with sample-accurate audio trim."""
import argparse, subprocess, time, os
from pathlib import Path
from src.movie import Movie
from PIL import Image

def main():
    os.chdir(Path(__file__).resolve().parent)
    p=argparse.ArgumentParser()
    p.add_argument('--start',type=float,default=0)
    p.add_argument('--end',type=float,default=195.1)
    p.add_argument('--width',type=int,default=1920,choices=[640,960,1280,1920])
    p.add_argument('--out',default='output/燦々 - Afterglow V2.mp4')
    p.add_argument('--cpu',action='store_true',help='Encode using libx264 instead of NVENC')
    p.add_argument('--still',type=float)
    args=p.parse_args()
    W=args.width;H=W*9//16
    m=Movie(W,H)
    out=Path(args.out)
    out.parent.mkdir(exist_ok=True,parents=True)
    if args.still is not None:
        assert 0<=args.still<195.1 and out.suffix.lower() in ('.png','.jpg')
        Image.frombytes('RGBA',(W,H),m.frame(args.still)).convert('RGB').save(out,quality=96)
        return
    start,end=round(args.start*60),round(args.end*60)
    assert 0<=start<end<=11706 and out.suffix.lower()=='.mp4'
    opts=['-c:v','libx264','-preset','fast','-crf','16'] if args.cpu else ['-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq','18','-b:v','0','-maxrate','26M','-bufsize','52M']
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-framerate','60','-i','pipe:0','-i','assets/song.mp3',
        '-map','0:v','-map','1:a','-af',f'atrim=start_sample={start*800}:end_sample={end*800},asetpts=PTS-STARTPTS',
        '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        *opts,'-g','120','-c:a','aac','-b:a','320k','-ar','48000','-metadata','title=燦々','-metadata','artist=Afterglow','-movflags','+faststart',str(out)]
    now=time.monotonic()
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=1024*1024) as ff:
        for n in range(start,end):
            frame=m.frame(n/60)
            ff.stdin.write(frame)
            if (n-start+1)%300==0 or n==end-1:
                elapsed=time.monotonic()-now
                print(f'{n-start+1}/{end-start}  {n/60:.2f}s  {(n-start+1)/elapsed:.1f} fps   {elapsed:.1f}s',flush=True)
        ff.stdin.close()
        if ff.wait():raise RuntimeError('Encoder failed. If NVENC is unavailable, try --cpu.')
if __name__=='__main__':main()
