import io, tempfile, zipfile, subprocess
from pathlib import Path
import streamlit as st
from engine import render

st.set_page_config(page_title='Vridhi Studio',page_icon='🎵',layout='wide')
st.title('VRIDHI STUDIO')
st.caption('VRIDHI PAGES · Learn. Create. Grow. · Cloud Music Studio')
st.info('No paid API required. Upload original or commercially licensed assets. Media is processed on the hosting server; do not upload sensitive material. No automatic publishing.')
with st.sidebar:
    st.header('Production tools')
    st.write('Music videos • Vertical previews • Thumbnails • SEO')
    st.caption('Cloud limits: 30 MB per upload; 720p up to 10 min; 1080p up to 2 min.')
    if st.button('Clear generated project'):
        st.session_state.pop('project',None)
        st.rerun()
with st.expander('AI prompts — use your preferred tools'):
    st.code('Create an original instrumental ambient track for deep work and coding. Warm synths, soft piano, gentle percussion, distinct evolving sections, no vocals, no imitation of existing artists.')
    st.code('Create original cinematic 16:9 artwork of a quiet futuristic workspace overlooking a rainy midnight city, midnight blue #101827 and mint #51D5AD accents, centered subject, no text, people or logos.')
    st.caption('Music and artwork generation are external. Verify commercial-use rights before importing.')
left,right=st.columns(2)
with left:
    name=st.text_input('Track / project name','Midnight Focus',max_chars=80)
    mood=st.text_input('Mood and intended audience','Calm ambient music for coding and studying',max_chars=300)
    audio=st.file_uploader('Original or licensed music',type=['mp3','wav','flac','m4a','ogg','aac'])
    image=st.file_uploader('Original or licensed artwork',type=['png','jpg','jpeg','webp'])
    if audio: st.audio(audio)
    if image: st.image(image,width=300)
with right:
    quality=st.selectbox('Resolution',['720p','1080p'])
    cap=10 if quality=='720p' else 2
    minutes=st.number_input('Duration in minutes (0 = source duration)',min_value=0.0,max_value=float(cap),value=0.0,step=0.5,key='minutes_'+quality)
    wave=st.checkbox('Animated waveform',value=False)
    short=st.checkbox('Generate vertical preview (up to 30 seconds)',value=True)
    start=st.number_input('Short start time (seconds)',min_value=0.0,value=0.0)
    loop=st.checkbox('Allow looping if source is shorter (review for repetitive content)')
    ai=st.checkbox('Music is AI-generated or synthetic',value=True)
rights=st.text_area('Private commercial-use license record (required)',placeholder='Provider, plan, date, license reference or own composition. Avoid personal information.')
credits=st.text_input('Public credits (optional)',max_chars=500,help='Only information safe to publish.')
confirmed=st.checkbox('I have verified commercial-use rights for all supplied assets.')
if st.button('Render project',type='primary',disabled=not(audio and image and name.strip() and rights.strip() and confirmed)):
    st.session_state.pop('project',None)
    try:
        with st.spinner('Rendering with FFmpeg on the cloud server…'):
            with tempfile.TemporaryDirectory(prefix='vridhi-') as td:
                root=Path(td); a=root/('audio'+Path(audio.name).suffix.lower()); b=root/('image'+Path(image.name).suffix.lower())
                a.write_bytes(audio.getvalue()); b.write_bytes(image.getvalue())
                out=root/'result'
                m=render(a,b,out,name,mood,credits,rights,ai,minutes,1280 if quality=='720p' else 1920,wave,short,start,loop)
                st.session_state['project']={p.name:p.read_bytes() for p in out.iterdir() if p.is_file()}
        st.success('Project rendered. Preview and review before publishing.')
    except subprocess.TimeoutExpired:
        st.error('Render exceeded the cloud time limit. Try a shorter 720p video without waveform.')
    except Exception as e:
        st.error(str(e))
if st.session_state.get('project'):
    files=st.session_state['project']
    st.header('Your finished project')
    st.video(files['video.mp4'])
    st.image(files['thumbnail.jpg'],width=480)
    st.code(files['youtube-copy.txt'].decode('utf-8'),language=None)
    if 'short.mp4' in files:
        st.subheader('Vertical preview')
        st.video(files['short.mp4'])
    for filename,data in files.items():
        mime={'mp4':'video/mp4','jpg':'image/jpeg','json':'application/json','txt':'text/plain'}[filename.split('.')[-1]]
        st.download_button('Save '+filename,data,file_name=filename,mime=mime,key='dl_'+filename)
    st.caption('Files are session-only. Save any outputs you need for YouTube before closing the app. The private license record is not part of public metadata.')
