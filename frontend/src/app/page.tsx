"use client";

import { useState } from "react";
import { Scissors, Download, Video, Loader2, PlayCircle, AlertCircle, Key } from "lucide-react";

export default function Home() {
  const [youtubeUrl, setYoutubeUrl] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [clips, setClips] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleProcess = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!youtubeUrl) {
      setError("Silakan masukkan URL YouTube terlebih dahulu.");
      return;
    }
    if (!apiKey) {
      setError("Silakan masukkan Gemini API Key kamu.");
      return;
    }
    
    setError("");
    setLoading(true);
    setClips([]);

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${apiUrl}/api/process`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ url: youtubeUrl, api_key: apiKey }),
      });

      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.detail || "Gagal memproses video");
      }

      const data = await res.json();
      setClips(data.clips);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-neutral-950 text-neutral-100 font-sans selection:bg-rose-500/30">
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden -z-10 pointer-events-none">
        <div className="absolute -top-1/2 -left-1/2 w-[100vw] h-[100vw] rounded-full bg-rose-600/5 blur-[150px] mix-blend-screen" />
        <div className="absolute top-1/2 right-0 w-[80vw] h-[80vw] rounded-full bg-orange-600/5 blur-[120px] mix-blend-screen" />
      </div>

      <main className="max-w-6xl mx-auto px-6 py-12 flex flex-col gap-12">
        <header className="flex flex-col items-center text-center gap-4 animate-in fade-in slide-in-from-bottom-4 duration-1000">
          <div className="p-4 bg-rose-500/10 rounded-2xl ring-1 ring-rose-500/20 mb-2">
            <Scissors className="w-10 h-10 text-rose-500" />
          </div>
          <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight">
            AI Viral <span className="text-transparent bg-clip-text bg-gradient-to-r from-rose-400 to-orange-500">Clipper!</span>
          </h1>
          <p className="text-neutral-400 max-w-xl text-lg">
            Temukan momen paling viral secara otomatis menggunakan kecerdasan buatan Google Gemini.
          </p>
        </header>

        <div className="grid md:grid-cols-[1fr_300px] gap-8 items-start">
          <div className="flex flex-col gap-8">
            <div className="bg-neutral-900/50 backdrop-blur-xl border border-neutral-800 rounded-3xl p-6 md:p-8 shadow-2xl shadow-black/50">
              <form onSubmit={handleProcess} className="flex flex-col gap-6">
                
                <div className="flex flex-col gap-2">
                  <label htmlFor="url" className="text-sm font-semibold text-neutral-300 flex items-center gap-2">
                    <Video className="w-4 h-4 text-rose-500" />
                    Link Video YouTube
                  </label>
                  <input
                    id="url"
                    type="url"
                    value={youtubeUrl}
                    onChange={(e) => setYoutubeUrl(e.target.value)}
                    placeholder="https://www.youtube.com/watch?v=..."
                    className="bg-neutral-950 border border-neutral-800 focus:border-rose-500/50 focus:ring-2 focus:ring-rose-500/20 rounded-xl px-4 py-3 outline-none transition-all"
                    disabled={loading}
                  />
                </div>

                <div className="flex flex-col gap-2">
                  <label htmlFor="apiKey" className="text-sm font-semibold text-neutral-300 flex items-center gap-2">
                    <Key className="w-4 h-4 text-orange-500" />
                    Gemini API Key
                  </label>
                  <input
                    id="apiKey"
                    type="password"
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                    placeholder="AIzaSy..."
                    className="bg-neutral-950 border border-neutral-800 focus:border-orange-500/50 focus:ring-2 focus:ring-orange-500/20 rounded-xl px-4 py-3 outline-none transition-all"
                    disabled={loading}
                  />
                  <p className="text-xs text-neutral-500 mt-1">
                    Dapatkan API Key gratis di <a href="https://aistudio.google.com/app/apikey" target="_blank" className="text-blue-400 hover:underline">Google AI Studio</a>.
                  </p>
                </div>

                {error && (
                  <div className="flex items-center gap-2 text-red-400 bg-red-400/10 p-4 rounded-xl border border-red-400/20 text-sm">
                    <AlertCircle className="w-5 h-5 shrink-0" />
                    <p>{error}</p>
                  </div>
                )}

                <button
                  type="submit"
                  disabled={loading || !youtubeUrl || !apiKey}
                  className="mt-2 w-full bg-gradient-to-r from-rose-500 to-orange-500 hover:from-rose-400 hover:to-orange-400 text-white font-bold py-4 rounded-xl shadow-lg shadow-rose-500/25 transition-all active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none flex items-center justify-center gap-2"
                >
                  {loading ? (
                    <>
                      <Loader2 className="w-5 h-5 animate-spin" />
                      AI Sedang Menonton & Memotong...
                    </>
                  ) : (
                    <>
                      <Scissors className="w-5 h-5" />
                      Cari Momen Viral!
                    </>
                  )}
                </button>
              </form>
            </div>

            {clips.length > 0 && (
              <div className="flex flex-col gap-6 animate-in fade-in slide-in-from-bottom-8 duration-700">
                <div className="flex items-center justify-between">
                  <h2 className="text-2xl font-bold flex items-center gap-2">
                    <PlayCircle className="text-rose-500 w-6 h-6" />
                    Momen Viral Pilihan AI
                  </h2>
                  <span className="bg-rose-500/20 text-rose-300 text-xs font-bold px-3 py-1 rounded-full border border-rose-500/20">
                    {clips.length} Klip
                  </span>
                </div>
                
                <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {clips.map((clip: any, index: number) => (
                    <div key={index} className="bg-neutral-900 border border-neutral-800 rounded-2xl overflow-hidden hover:border-neutral-700 transition-colors group flex flex-col">
                      <div className="aspect-[9/16] bg-black relative">
                        <video 
                          src={`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}${clip.url}`} 
                          controls
                          className="w-full h-full object-contain"
                        />
                      </div>
                      <div className="p-4 flex flex-col gap-3 flex-1">
                        <div>
                          <h3 className="font-bold text-lg leading-tight mb-1">{clip.judul}</h3>
                          <span className="text-xs font-mono text-neutral-400 bg-neutral-800 px-2 py-1 rounded-md mb-2 inline-block">⏱️ {clip.durasi}</span>
                          <div className="text-sm text-neutral-300 bg-neutral-800/50 p-3 rounded-lg border border-neutral-700/50 mt-1">
                            <span className="block text-xs font-bold text-orange-400 mb-1">🤖 Analisis AI:</span>
                            {clip.alasan_viral}
                          </div>
                        </div>
                        <div className="mt-auto pt-4">
                          <a
                            href={`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}${clip.url}`}
                            download
                            className="w-full bg-neutral-800 hover:bg-neutral-700 text-sm font-semibold py-2.5 rounded-lg flex items-center justify-center gap-2 transition-colors group-hover:bg-rose-500/10 group-hover:text-rose-400"
                          >
                            <Download className="w-4 h-4" />
                            Download Klip
                          </a>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="bg-neutral-900/30 border border-neutral-800/50 rounded-3xl p-6 hidden md:flex flex-col gap-6 sticky top-6">
            <div className="aspect-video bg-neutral-800 rounded-xl overflow-hidden relative">
              <img 
                src="https://images.unsplash.com/photo-1611162616305-c69b3fa7fbe0?q=80&w=1000" 
                alt="Content Creation"
                className="w-full h-full object-cover opacity-60"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent flex items-end p-4">
                <span className="font-bold text-sm text-orange-400">Powered by Gemini AI</span>
              </div>
            </div>
            
            <div>
              <h3 className="font-bold text-lg mb-3">Cara Kerja AI:</h3>
              <ul className="space-y-3 text-sm text-neutral-400">
                <li className="flex items-start gap-2">
                  <span className="text-rose-500 font-bold">1.</span>
                  AI membaca subtitle (atau mendengar audio) dari video.
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-rose-500 font-bold">2.</span>
                  Mencari momen dengan hook dan emosi terbaik.
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-rose-500 font-bold">3.</span>
                  Membuat judul clickbait dan memotong video.
                </li>
              </ul>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
