"""Integrity checks on the offline timeline, font repertoire and rendered movies."""
import os,sys,json,subprocess,math
from pathlib import Path
from fontTools.ttLib import TTFont
from scipy.signal import correlate
import numpy as np
from src.movie import read,MODES,Movie
os.chdir(Path(__file__).resolve().parent)
rows=read('glyphs')
shots=read('scenes')
FONT={'s':'NotoSerifJP-VF.ttf','l':'NotoSerifJP-VF.ttf','h':'UDDigiKyokashoN-R.ttc',
      'k':'UDDigiKyokashoN-B.ttc','n':'BIZ-UDGothicB.ttc','b':'NotoSansJP-VF.ttf','z':'NotoSansSC-VF.ttf'}
def cmap(file):
    with TTFont(Path(os.getenv('WINDIR','C:/Windows'),'Fonts',file),fontNumber=0) as f:
        return f.getBestCmap().keys()
chars={k:set(cmap(v)) for k,v in FONT.items()}
def timeline():
    count=0
    errors=[]
    last=0
    for row in rows:
        assert row['start']>=last
        last=row['end']
        assert all(ord(c) in chars['z'] for c in row['zh']),row['id']
        sung=[g for g in row['glyphs'] if g['reading']]
        assert row['start']==sung[0]['at']
        for g in row['glyphs']:
            assert ord(g['ch']) in chars[g['font']],(g['font'],g['ch'])
            assert row['start']<=g['at']<g['until']<=last
            assert (g['ch'] in '「」、')==bool(not g['reading'])
            if g['reading']:
                count+=1
                first=math.ceil(60*g['at']-1e-8)/60
                assert first<g['until']
                errors.append(first-g['at'])
        assert all(a['at']<b['at'] for a,b in zip(sung,sung[1:]))
    print('Cues',count,' / max scheduling delay vs cue (ms)',round(max(errors)*1000,2))
    a=shots['shots']
    assert all(s[1] in MODES and s[2] in shots['palette'] for s in a)
    assert all(x[0]<y[0] for x,y in zip(a,a[1:]))
    assert all(ord(ch) in chars['h'] for ch in '作詞・作曲じん')
    assert all(ord(ch) in chars['l'] for ch in '編曲廣澤優也(HANO)')
    assert all(ord(ch) in chars['s'] for ch in '燦々')
    print('Fonts, ordering, shots OK')
def silent_pass():
    # Execute actual frame scheduling with drawing primitives replaced by counters.
    class Count(Movie):
        def __init__(self):
            self.shots=shots['shots']
            self.cuts=[s[0] for s in self.shots]+[195.1]
            self.pals=shots['palette']
            self.rows=rows;self.starts=[r['start'] for r in rows]
            self.picks=[];self.beats=read('beats')['beats']
            self.light=np.zeros(11706);self.specks=[(0,0,0,0)]*137
        def letter(self,*args,**kwargs):self.text_count+=1
        def line(self,*args,**kwargs):self.text_count+=1
        def width(self,word,*args):return len(word)
        def shape(self,*args):pass
        def background(self,*args):pass
        def instrument(self,*args):pass
        def finish(self):return self.text_count
    m=Count()
    for n in range(11706):
        t=n/60
        letters=m.frame(t)
        if 72.87<=t<94.56 or t>=163.49 or 51.29<=t<53.086 or 132.60<=t<134.016:
            assert not letters,t
    print('All 11706 frame calls checked. No interlude/outro type.')
def mono(p):
    args=['ffmpeg','-v','error','-i',p,'-vn','-ar','12000','-ac','1','-f','f32le','pipe:']
    return np.frombuffer(subprocess.check_output(args),dtype='f')
def movie(path,start,duration):
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))
    video,audio=probe['streams']
    assert (video['codec_name'],video['width'],video['height'],video['r_frame_rate'])==('h264',1920,1080,'60/1')
    assert (audio['codec_name'],audio['sample_rate'],audio['channels'])==('aac','48000',2)
    assert int(video['nb_frames'])==round(duration*60)
    for stream in (video,audio):
        assert abs(float(stream['duration'])-duration)<.001 and abs(float(stream['start_time']))<.001
    mix=mono(path)
    offsets=[]
    for dt in np.linspace(.65,duration-3.75,17):
        a=round(dt*12000)
        x=ref[a+start*12000:a+start*12000+16000]
        y=mix[a:a+len(x)]
        c=correlate(y,x,method='fft')
        assert c.max()/np.linalg.norm(x)/np.linalg.norm(y)>.96
        offsets.append(abs(int(np.argmax(c))-len(x)+1)/12)
    print(path,video['nb_frames'],'frames, max audio drift in 17 samples (ms)',max(offsets))
    assert max(offsets)<1
timeline()
silent_pass()
if '--timeline' not in sys.argv:
    ref=mono('assets/song.mp3')
    for idx,a,b in [(1,37,62),(2,73,105),(3,133,168)]:movie('output/preview_%02d.mp4'%idx,a,b-a)
    if '--preview' not in sys.argv:movie('output/燦々 - Afterglow V2.mp4',0,195.1)
