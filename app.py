import streamlit as st
from moviepy.editor import VideoFileClip
import yt_dlp
import os
import shutil

# --- Konfigurasi Tampilan ---
st.set_page_config(page_title="Gass Clipper YouTube!", page_icon="🎬", layout="wide")

st.title("🎬 Gass Clipper! - YouTube ke Shorts Otomatis")
st.markdown("Masukkan link YouTube, unduh otomatis, dan download klip hasilnya langsung dari browser!")

# --- Bagian Input Sidebar ---
st.sidebar.header("Pengaturan")
youtube_url = st.sidebar.text_input("Masukkan Link Video YouTube", placeholder="https://www.youtube.com/watch?v=...")
durasi_klip = st.sidebar.slider("Durasi per klip (detik)", min_value=10, max_value=60, value=30, step=5)

# Fungsi untuk download video dari YouTube menggunakan yt-dlp
def download_youtube_video(url):
    ydl_opts = {
        # Mengunci format ke resolusi stabil (maksimal 480p/720p) agar proses rendering cepat dan hemat RAM
        'format': 'best[height<=720][ext=mp4]/best[ext=mp4]/best',
        'outtmpl': 'downloaded_youtube_video.%(ext)s',
        'noplaylist': True,
        'quiet': True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

# --- Inisialisasi Session State ---
# Menjaga data agar tidak hilang atau ter-reset saat user mengklik tombol download klip
if 'klip_ready' not in st.session_state:
    st.session_state.klip_ready = False
if 'daftar_klip' not in st.session_state:
    st.session_state.daftar_klip = []
if 'output_folder' not in st.session_state:
    st.session_state.output_folder = "hasil_klip_youtube"

# --- Proses Utama ---
if youtube_url:
    st.info(f"Link terdeteksi! Siap memproses video dari: `{youtube_url}`")
    gass_button = st.sidebar.button("GASS DOWNLOAD & POTONG!")

    if gass_button:
        try:
            # Reset state setiap kali tombol utama ditekan ulang
            st.session_state.klip_ready = False
            st.session_state.daftar_klip = []
            
            status_text = st.empty()
            prog_bar = st.progress(0)
            
            # --- Langkah 1: Download dari YouTube ---
            status_text.text("🔄 Sedang mengunduh video dari YouTube... Mohon tunggu...")
            prog_bar.progress(15)
            
            temp_video_path = "downloaded_youtube_video.mp4"
            if os.path.exists(temp_video_path):
                os.remove(temp_video_path)
                
            downloaded_file = download_youtube_video(youtube_url)
            
            # --- Langkah 2: Inisialisasi Folder Output ---
            status_text.text("📁 Menyiapkan penyimpanan klip...")
            prog_bar.progress(40)
            
            if os.path.exists(st.session_state.output_folder):
                shutil.rmtree(st.session_state.output_folder)
            os.makedirs(st.session_state.output_folder)
            
            # --- Langkah 3: Potong Video ---
            status_text.text("🎬 Membuka video dan mendeteksi durasi...")
            prog_bar.progress(50)
            
            video = VideoFileClip(downloaded_file)
            durasi_total = int(video.duration)
            jumlah_klip = durasi_total // durasi_klip
            
            st.write(f"--- Mulai memotong... Total durasi video YouTube: {durasi_total} detik ---")
            
            temp_daftar_klip = []
            for i in range(jumlah_klip + 1):
                start_time = i * durasi_klip
                end_time = start_time + durasi_klip
                
                if start_time >= durasi_total:
                    break
                if end_time > durasi_total:
                    end_time = durasi_total
                
                status_text.text(f"✂️ Sedang memproses Klip {i+1}/{jumlah_klip+1} ({start_time}s - {end_time}s)...")
                
                klip_potongan = video.subclip(start_time, end_time)
                nama_file_klip = f"klip_{i+1}.mp4"
                path_file_output = os.path.join(st.session_state.output_folder, nama_file_klip)
                
                # Render video potongan dengan preset ultrafast agar hemat CPU server/laptop
                klip_potongan.write_videofile(
                    path_file_output, 
                    codec="libx264", 
                    audio_codec="aac", 
                    preset="ultrafast", 
                    logger=None
                )
                
                # Catat informasi klip ke dalam list
                temp_daftar_klip.append({
                    "nama": f"Klip {i+1}",
                    "path": path_file_output,
                    "durasi": f"{start_time}s - {end_time}s"
                })
                
                persen_progress = 50 + int((i + 1) / (jumlah_klip + 1) * 50)
                prog_bar.progress(persen_progress)
            
            # Masukkan hasil akhir ke session state
            st.session_state.daftar_klip = temp_daftar_klip
            st.session_state.klip_ready = True
            
            # --- Langkah 4: Pembersihan File Mentah ---
            video.close()
            if os.path.exists(downloaded_file):
                os.remove(downloaded_file)
                
            status_text.text("🎉 POTONG VIDEO SELESAI!")
            st.success("Gass pol! Video sukses dipotong. Silakan cek dan download hasilnya di bawah.")
            
        except Exception as e:
            st.error(f"Aduh, ada kendala saat memproses: {e}")

    # --- Tampilan Grid Hasil Klip di UI (Responsive & Clean) ---
    if st.session_state.klip_ready:
        st.markdown("---")
        st.subheader("📥 Hasil Potongan Klip Video")
        
        # Grid layout: Membagi 3 kolom di layar PC/Laptop besar
        kolom_per_baris = 3
        for i in range(0, len(st.session_state.daftar_klip), kolom_per_baris):
            cols = st.columns(kolom_per_baris)
            for j, col in enumerate(cols):
                index_klip = i + j
                if index_klip < len(st.session_state.daftar_klip):
                    klip = st.session_state.daftar_klip[index_klip]
                    
                    with col:
                        # Menggunakan container ber-border agar visual berbentuk 'Card' yang responsif di HP
                        with st.container(border=True):
                            st.write(f"**🎬 {klip['nama']}**")
                            st.caption(f"⏱️ Durasi: {klip['durasi']}")
                            
                            # Mengubah file video menjadi format binary agar dapat diunduh browser
                            with open(klip['path'], "rb") as file_video:
                                data_video = file_video.read()
                                
                                # Tampilkan pemutar video bawaan streamlit
                                st.video(data_video)
                                
                                # Tombol unduh khusus per klip video
                                st.download_button(
                                    label=f"Download {klip['nama']}",
                                    data=data_video,
                                    file_name=f"{klip['nama'].lower().replace(' ', '_')}.mp4",
                                    mime="video/mp4",
                                    key=f"btn_{klip['path']}",
                                    use_container_width=True # Tombol otomatis melebar penuh mengikuti box card
                                )

else:
    st.info("Silakan tempel (paste) link video YouTube pada kolom di sebelah kiri terlebih dahulu untuk memulai!")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        st.image("https://images.unsplash.com/photo-1611162616305-c69b3fa7fbe0?q=80&w=1000", caption="Otomatisasi konten YouTube ke Shorts jadi makin gampang!")
    with col2:
        st.markdown("""
        ### Cara Kerja & Fitur Baru:
        1. **Paste Link YouTube:** Cukup masukkan URL video YouTube apa saja di sidebar.
        2. **Auto Download:** Sistem akan mengunduh aset video secara latar belakang.
        3. **Responsive Grid Layout:** Klip video tersusun rapi dalam bentuk *cards* interaktif yang ramah saat dibuka di HP maupun Laptop.
        4. **Direct Download:** Download hasil klip satu per satu langsung dari halaman web browser kamu!
        """)