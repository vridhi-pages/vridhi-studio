"""Bounded FFmpeg rendering with no network calls."""
import json, subprocess, shutil
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont

def run(args, timeout=600):
    p=subprocess.run([str(x) for x in args],capture_output=True,text=True,timeout=timeout)
    if p.returncode: raise RuntimeError(p.stderr[-2000:])
    return p.stdout

def duration(path):
    d=json.loads(run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',path],30))
    if not any(s.get('codec_type')=='audio' for s in d['streams']):
        raise ValueError('No audio stream found.')
    t=float(d['format']['duration'])
    if not 0<t<86400: raise ValueError('Invalid audio duration.')
    return t

def artwork(src,dst,size):
    with Image.open(src) as im:
        ImageOps.fit(ImageOps.exif_transpose(im).convert('RGB'),size,method=Image.Resampling.LANCZOS).save(dst)

def font(size):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)
    except OSError: return ImageFont.load_default()

def thumbnail(src,dst,title):
    artwork(src,dst,(1280,720))
    with Image.open(dst) as im: canvas=im.convert('RGBA')
    overlay=Image.new('RGBA',canvas.size); d=ImageDraw.Draw(overlay)
    for x in range(1000): d.line((x,0,x,720),fill=(16,24,39,int(220*(1-x/1000))))
    canvas=Image.alpha_composite(canvas,overlay); d=ImageDraw.Draw(canvas)
    f=font(70); words=title.upper().split(); lines=[]; line=''
    for word in words:
        trial=(line+' '+word).strip()
        if line and d.textlength(trial,font=f)>800: lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    for i,line in enumerate(lines[:4]):
        while d.textlength(line,font=f)>1150 and len(line)>1: line=line[:-1]
        d.text((55,90+i*85),line,font=f,fill='white')
    d.text((55,630),'VRIDHI PAGES / MUSIC',font=font(28),fill='#51D5AD')
    canvas.convert('RGB').save(dst,quality=92)

def metadata(name,mood,credits,ai,seconds):
    title=f'{name} | Deep Focus Music for Concentration ({seconds/60:.0f} Min)'[:100]
    desc=f'{name} — {mood}.\n\nProduced by Vridhi Pages.\n'+(f'Credits: {credits}\n' if credits else '')+('AI-assisted music production.\n' if ai else '')+'\nSubscribe: https://www.youtube.com/@vridhi-pages\nLearn. Create. Grow.\n\n#FocusMusic #VridhiPages #AmbientMusic'
    return {'title':title,'description':desc,'tags':['focus music','deep focus music','focus music for work','ambient music','coding music','study music','Vridhi Pages'],'category':'Music','privacy':'private','synthetic_content_disclosure':ai,'duration_seconds':seconds,'short_title':(name+' | A Moment of Focus #Shorts')[:100]}

def render(audio,image,out,name,mood,credits,rights,ai,minutes,width,wave,short,short_start,loop):
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'): raise RuntimeError('FFmpeg is missing.')
    original=duration(audio)
    seconds=minutes*60 if minutes else original
    limit=120 if width==1920 else 600
    if seconds>limit: raise ValueError(f'Cloud limit: {limit//60} minutes at this resolution. Choose a shorter duration.')
    if seconds>original+0.1 and not loop: raise ValueError('Target exceeds source duration. Supply a longer arrangement or enable looping.')
    if not rights.strip(): raise ValueError('License evidence required.')
    out=Path(out); out.mkdir(exist_ok=True)
    height=width*9//16; fps=24
    bg=out/'background.png'; artwork(image,bg,(width,height))
    args=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-filter_complex_threads','1','-filter_threads','1','-loop','1','-framerate',str(fps),'-i',bg]
    if seconds>original+0.1: args+=['-stream_loop','-1']
    args+=['-i',audio]
    if wave:
        graph=f'[1:a]showwaves=s={width}x{height//8}:mode=line:rate={fps}:colors=0x51D5AD,format=rgba,colorkey=0x000000:0.08:0.1[w];[0:v][w]overlay=0:H-h-20,format=yuv420p[v]'
        args+=['-filter_complex',graph,'-map','[v]']
    else: args+=['-map','0:v:0','-vf','format=yuv420p']
    fade=min(2,seconds/4)
    args+=['-map','1:a:0','-af',f'afade=t=in:st=0:d={fade},afade=t=out:st={max(0,seconds-fade)}:d={fade}','-t',str(seconds),'-c:v','libx264','-preset','ultrafast','-crf','25','-threads','2','-maxrate','1200k','-bufsize','2400k','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart',out/'video.mp4']
    run(args)
    if short:
        start=max(0,min(short_start,max(0,seconds-1)))
        run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-ss',str(start),'-i',out/'video.mp4','-t',str(min(30,seconds-start)),'-vf','scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1','-c:v','libx264','-preset','ultrafast','-threads','2','-crf','25','-c:a','aac','-b:a','128k','-movflags','+faststart',out/'short.mp4'])
    thumbnail(image,out/'thumbnail.jpg',name)
    m=metadata(name,mood,credits,ai,seconds)
    (out/'metadata.json').write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding='utf-8')
    (out/'youtube-copy.txt').write_text(m['title']+'\n\n'+m['description']+'\n\nTags: '+', '.join(m['tags'])+'\n\nShort title: '+m['short_title'],encoding='utf-8')
    (out/'review.txt').write_text('PRIVATE LICENSE RECORD — do not publish\n'+rights+'\n\nReview audio, crops, rights, privacy, disclosure and YouTube copyright checks before publishing.',encoding='utf-8')
    bg.unlink()
    return m
