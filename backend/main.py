import os
import shutil
import uuid
import json
from urllib.parse import urlparse, parse_qs
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from moviepy.editor import VideoFileClip
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi
from google import genai
from google.genai import types

app = FastAPI(title="AI Viral Clipper API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OUTPUT_FOLDER = "output_clips"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
app.mount("/clips", StaticFiles(directory=OUTPUT_FOLDER), name="clips")

class VideoRequest(BaseModel):
    url: str
    api_key: str


def get_video_id(url: str):
    query = urlparse(url)
    if query.hostname == 'youtu.be':
        return query.path[1:]
    if query.hostname in ('www.youtube.com', 'youtube.com'):
        if query.path == '/watch':
            p = parse_qs(query.query)
            return p.get('v', [None])[0]
        if query.path[:7] == '/embed/':
            return query.path.split('/')[2]
        if query.path[:3] == '/v/':
            return query.path.split('/')[2]
    return None

def get_transcript_text(video_id: str) -> str:
    try:
        ytt_api = YouTubeTranscriptApi()
        transcript_list = ytt_api.list(video_id)
        try:
            transcript = transcript_list.find_transcript(['id', 'en'])
        except:
            # Fallback to the first available transcript if 'id' or 'en' are not found
            transcript = next(iter(transcript_list))
        
        data = transcript.fetch()
        
        full_text = []
        for t in data:
            start = int(t['start'])
            text = t['text']
            full_text.append(f"[{start}s] {text}")
        return "\n".join(full_text)
    except Exception as e:
        print(f"Transcript tidak tersedia: {e}")
        return None

def download_youtube_video(url: str, session_id: str, format_type: str = 'video') -> str:
    # format_type: 'video' or 'audio'
    if format_type == 'audio':
        ydl_opts = {
            'format': 'm4a/bestaudio/best',
            'outtmpl': f'temp_{session_id}_audio.%(ext)s',
            'noplaylist': True,
            'quiet': True
        }
    else:
        ydl_opts = {
            'format': 'best[height<=720][ext=mp4]/best[ext=mp4]/best',
            'outtmpl': f'temp_{session_id}_video.%(ext)s',
            'noplaylist': True,
            'quiet': True
        }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

def get_highlights_from_text(transcript_text: str, api_key: str):
    client = genai.Client(api_key=api_key)
    prompt = f"""Kamu adalah ahli pembuat konten viral TikTok dan YouTube Shorts.
Berikut adalah transkrip video YouTube beserta waktu (detik) di tiap kalimatnya:
{transcript_text}

Tugasmu:
Pilih 3 bagian (klip) paling menarik, lucu, atau penuh wawasan yang berpotensi viral.
Kembalikan respon HANYA dalam format JSON dengan array of objects:
[
  {{
    "start_time": (integer detik mulai klip),
    "end_time": (integer detik selesai klip),
    "judul": (string, judul clickbait klip),
    "alasan_viral": (string, jelaskan kenapa klip ini akan viral)
  }}
]
Durasi klip antara 15 hingga 60 detik."""
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        )
    )
    return json.loads(response.text)

def get_highlights_from_audio(audio_path: str, api_key: str):
    import time
    client = genai.Client(api_key=api_key)
    print("Mengunggah audio ke Gemini...")
    audio_file = client.files.upload(file=audio_path)
    
    print("Menunggu Gemini memproses audio...")
    while audio_file.state.name == 'PROCESSING':
        time.sleep(2)
        audio_file = client.files.get(name=audio_file.name)
        
    if audio_file.state.name == 'FAILED':
        raise Exception("Gagal memproses audio di server Gemini.")
        
    print("Audio siap! Meminta analisis momen viral...")
    prompt = """Kamu adalah ahli pembuat konten viral TikTok dan YouTube Shorts.
Dengarkan file audio dari video YouTube ini.
Tugasmu:
Pilih 3 bagian (klip) paling menarik, lucu, atau penuh wawasan yang berpotensi viral.
Kembalikan respon HANYA dalam format JSON dengan array of objects:
[
  {{
    "start_time": (integer detik mulai klip),
    "end_time": (integer detik selesai klip),
    "judul": (string, judul clickbait klip),
    "alasan_viral": (string, jelaskan kenapa klip ini akan viral)
  }}
]
Durasi klip antara 15 hingga 60 detik."""

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[audio_file, prompt],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        )
    )
    return json.loads(response.text)


@app.post("/api/process")
def process_video(req: VideoRequest):
    temp_files_to_clean = []
    try:
        session_id = str(uuid.uuid4())
        session_folder = os.path.join(OUTPUT_FOLDER, session_id)
        os.makedirs(session_folder, exist_ok=True)
        
        video_id = get_video_id(req.url)
        if not video_id:
            raise HTTPException(status_code=400, detail="URL YouTube tidak valid")

        # 1. Cari Highlights dengan AI
        print("Mencari Transcript...")
        transcript = get_transcript_text(video_id)
        
        highlights = []
        if transcript:
            print("Transcript ditemukan! Menganalisis dengan Gemini...")
            highlights = get_highlights_from_text(transcript, req.api_key)
        else:
            print("Transcript TIDAK ditemukan! Fallback ke Audio Gemini...")
            downloaded_audio = download_youtube_video(req.url, session_id, format_type='audio')
            temp_files_to_clean.append(downloaded_audio)
            highlights = get_highlights_from_audio(downloaded_audio, req.api_key)

        if not highlights or len(highlights) == 0:
            raise HTTPException(status_code=500, detail="AI gagal menemukan highlight.")
            
        # 2. Download video asli untuk dipotong
        print("Mendownload Video...")
        downloaded_video = download_youtube_video(req.url, session_id, format_type='video')
        temp_files_to_clean.append(downloaded_video)

        # 3. Potong video berdasarkan highlight dari AI
        print("Memotong Video...")
        video = VideoFileClip(downloaded_video)
        durasi_total = int(video.duration)
        
        hasil_klip = []
        
        for i, h in enumerate(highlights):
            start_time = int(h.get('start_time', 0))
            end_time = int(h.get('end_time', 0))
            
            # Validasi durasi
            if start_time >= durasi_total:
                continue
            if end_time > durasi_total:
                end_time = durasi_total
            if end_time <= start_time:
                end_time = start_time + 30
                
            klip_potongan = video.subclip(start_time, end_time)
            nama_file_klip = f"klip_viral_{i+1}.mp4"
            path_file_output = os.path.join(session_folder, nama_file_klip)
            
            klip_potongan.write_videofile(
                path_file_output, 
                codec="libx264", 
                audio_codec="aac", 
                preset="ultrafast", 
                logger=None
            )
            
            clip_url = f"/clips/{session_id}/{nama_file_klip}"
            
            hasil_klip.append({
                "judul": h.get('judul', f"Klip {i+1}"),
                "alasan_viral": h.get('alasan_viral', "Menarik!"),
                "url": clip_url,
                "durasi": f"{start_time}s - {end_time}s"
            })

        video.close()
        
        # Cleanup
        for f in temp_files_to_clean:
            if os.path.exists(f):
                os.remove(f)

        return {
            "status": "success",
            "message": "AI berhasil memotong video viral!",
            "session_id": session_id,
            "clips": hasil_klip
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        for f in temp_files_to_clean:
            if os.path.exists(f):
                try:
                    os.remove(f)
                except:
                    pass
        raise HTTPException(status_code=500, detail=str(e))
