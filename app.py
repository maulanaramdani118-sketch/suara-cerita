import os
import io
import asyncio
import logging
from flask import Flask, render_template_string, request, send_file, jsonify
import edge_tts

app = Flask(__name__)

VOICES = {
    "pria": "id-ID-ArdiNeural",
    "perempuan": "id-ID-GadisNeural",
}
TONES = {
    "santai": (-8, -2),
    "tegas": (-3, 2),
    "ceria": (10, 5),
    "netral": (0, 0),
}

PAGE = r"""
<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0b1020">
<title>Suara Cerita — Studio Text to Speech</title>
<style>
:root{color-scheme:dark;--bg:#0b1020;--panel:#141d33;--panel2:#10182b;--line:#2a3858;--muted:#9eacc8;--white:#f4f6ff;--blue:#8ba7ff;--violet:#b49aff}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at 50% -15%,#293967 0,transparent 55%),var(--bg);color:var(--white);font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;min-height:100vh}
main{width:min(760px,100%);margin:auto;padding:26px 16px calc(36px + env(safe-area-inset-bottom))}
header{display:flex;align-items:center;gap:13px;margin-bottom:24px}.logo{width:48px;height:48px;border-radius:16px;display:grid;place-items:center;font-size:25px;background:linear-gradient(135deg,#7798ff,#b28cff);box-shadow:0 8px 28px #8ba7ff44}
h1{font-size:25px;line-height:1.1;margin:0;letter-spacing:-.7px}.subtitle{margin:5px 0 0;color:var(--muted);font-size:13px}
.hero{padding:18px 19px;border:1px solid #35466d;background:linear-gradient(120deg,#1d2a4b,#191f3b);border-radius:20px;margin-bottom:16px}.eyebrow{font-size:10px;letter-spacing:1.6px;color:#b8c8ff;font-weight:800}.hero h2{font-size:19px;margin:8px 0 5px}.hero p{font-size:13px;color:#bdc9e2;line-height:1.5;margin:0}
.panel{background:rgba(20,29,51,.96);border:1px solid var(--line);border-radius:20px;padding:18px;margin-bottom:14px;box-shadow:0 14px 38px #0002}
.section-title{display:flex;align-items:center;gap:9px;font-size:15px;font-weight:800;margin:0 0 15px}.num{display:grid;place-items:center;width:25px;height:25px;border-radius:8px;background:#29395f;color:#cdd9ff;font-size:12px}
label{display:block;font-size:12px;font-weight:750;color:#dbe5ff;margin:0 0 8px}
textarea,select{width:100%;border:1px solid #354464;background:#0c1528;color:var(--white);border-radius:13px;padding:13px;font:inherit;font-size:14px;outline:none}
textarea{min-height:190px;resize:vertical;line-height:1.6}textarea:focus,select:focus{border-color:var(--blue);box-shadow:0 0 0 3px #8ba7ff20}
.counter{font-size:11px;color:var(--muted);text-align:right;margin-top:6px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}.field{margin-bottom:15px}.field:last-child{margin-bottom:0}
.gender{display:grid;grid-template-columns:1fr 1fr;gap:9px}.gender label{margin:0}.gender input{position:absolute;opacity:0;pointer-events:none}.gender span{display:flex;align-items:center;justify-content:center;gap:7px;padding:13px 8px;border:1px solid #354464;border-radius:12px;background:#0c1528;color:#dbe5ff;font-size:13px}.gender input:checked+span{border-color:var(--blue);background:#253354;box-shadow:inset 0 0 0 1px var(--blue)}
.primary{width:100%;border:0;border-radius:14px;padding:16px 14px;margin-top:5px;background:linear-gradient(105deg,#8ba7ff,#b49aff);color:#10172c;font-weight:850;font-size:15px;box-shadow:0 9px 24px #8ba7ff2b;cursor:pointer}.primary:disabled{opacity:.55;cursor:wait}
.status{font-size:12px;color:var(--muted);min-height:19px;margin:12px 2px 0;line-height:1.45}
.result{display:none;margin-top:14px;padding:15px;background:#0d1c25;border:1px solid #285445;border-radius:15px}.result strong{color:#a7f3d0;font-size:14px}.result audio{display:block;width:100%;margin:12px 0}.download{display:block;text-align:center;text-decoration:none;background:#1b4738;color:#b8f7dc;padding:13px;border-radius:11px;font-size:13px;font-weight:800}
.foot{font-size:11px;color:#8795b2;line-height:1.55;text-align:center;padding:8px 10px}
@media(min-width:650px){main{padding-top:42px}.hero{padding:23px}.panel{padding:22px}textarea{min-height:210px}}
@media(max-width:380px){h1{font-size:22px}.grid{grid-template-columns:1fr}.panel{padding:15px}}
</style></head>
<body><main>
<header><div class="logo">🎙️</div><div><h1>Suara Cerita</h1><p class="subtitle">Studio pembuat audio storytelling</p></div></header>
<section class="hero"><div class="eyebrow">TEXT TO SPEECH STUDIO</div><h2>Ubah tulisanmu jadi suara.</h2><p>Pilih karakter suara, atur gaya bercerita, lalu buat audio MP3 yang bisa langsung kamu unduh.</p></section>
<section class="panel">
<h3 class="section-title"><span class="num">1</span> Masukkan naskah</h3>
<div class="field"><label for="script">Teks storytelling</label><textarea id="script" maxlength="12000" placeholder="Contoh: Pada suatu hari, seorang anak bermimpi menjadi pemain sepak bola terbaik di dunia..."></textarea><div class="counter"><span id="count">0</span> / 12.000 karakter</div></div>
</section>
<section class="panel">
<h3 class="section-title"><span class="num">2</span> Atur karakter suara</h3>
<div class="field"><label>Jenis suara</label><div class="gender">
<label><input type="radio" name="gender" value="pria" checked><span>👨 Suara pria</span></label>
<label><input type="radio" name="gender" value="perempuan"><span>👩 Suara perempuan</span></label>
</div></div>
<div class="grid">
<div class="field"><label for="tone">Gaya bercerita</label><select id="tone"><option value="santai">Santai</option><option value="tegas">Tegas</option><option value="ceria">Ceria</option><option value="netral">Natural</option></select></div>
<div class="field"><label for="speed">Kecepatan</label><select id="speed"><option value="lambat">Lambat</option><option value="normal" selected>Normal</option><option value="cepat">Cepat</option></select></div>
</div>
<button class="primary" id="make" onclick="generate()">🎧 Buat audio sekarang</button>
<div class="status" id="status" role="status" aria-live="polite"></div>
<div class="result" id="result"><strong>✓ Audio berhasil dibuat</strong><audio id="player" controls></audio><a class="download" id="download" download="suara-storytelling.mp3">⬇ Unduh audio MP3</a></div>
</section>
<p class="foot">Pembuatan audio memerlukan koneksi internet. Gaya suara diatur melalui tempo dan pitch; karakter emosional dapat bervariasi mengikuti mesin suara.</p>
</main>
<script>
const input=document.getElementById('script');
input.addEventListener('input',()=>document.getElementById('count').textContent=input.value.length);
async function generate(){
 const text=input.value.trim(),btn=document.getElementById('make'),status=document.getElementById('status');
 if(!text){status.textContent='Silakan masukkan teks cerita terlebih dahulu.';input.focus();return}
 btn.disabled=true;btn.textContent='⏳ Sedang membuat audio...';status.textContent='Sedang memproses suara. Jangan tutup halaman ini.';
 document.getElementById('result').style.display='none';
 try{
  const res=await fetch('/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text,gender:document.querySelector('input[name="gender"]:checked').value,tone:document.getElementById('tone').value,speed:document.getElementById('speed').value})});
  if(!res.ok){let msg='Audio gagal dibuat. Coba lagi.';try{msg=(await res.json()).error||msg}catch{}throw new Error(msg)}
  const blob=await res.blob(),url=URL.createObjectURL(blob),player=document.getElementById('player'),link=document.getElementById('download');
  if(player.dataset.url)URL.revokeObjectURL(player.dataset.url);player.src=url;player.dataset.url=url;link.href=url;
  document.getElementById('result').style.display='block';status.textContent='Selesai! Putar audio atau unduh file MP3.';
 }catch(e){status.textContent=e.message}
 finally{btn.disabled=false;btn.textContent='🎧 Buat audio sekarang'}
}
</script></body></html>
"""

@app.get("/")
def home():
    return render_template_string(PAGE)

@app.post("/generate")
def generate():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify(error="Teks belum diisi."), 400
    if len(text) > 12000:
        return jsonify(error="Maksimal 12.000 karakter."), 400
    voice = VOICES.get(data.get("gender"), VOICES["pria"])
    tone_rate, tone_pitch = TONES.get(data.get("tone"), TONES["netral"])
    speed_delta = {"lambat": -12, "normal": 0, "cepat": 12}.get(data.get("speed"), 0)
    rate = f"{tone_rate + speed_delta:+d}%"
    pitch = f"{tone_pitch:+d}Hz"

    async def synthesize():
        out = io.BytesIO()
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                out.write(chunk["data"])
        out.seek(0)
        return out

    try:
        audio = asyncio.run(synthesize())
        if audio.getbuffer().nbytes == 0:
            return jsonify(error="Audio kosong. Silakan coba kembali."), 502
        return send_file(audio, mimetype="audio/mpeg", as_attachment=True,
                         download_name="suara-storytelling.mp3")
    except Exception:
        app.logger.exception("TTS error")
        return jsonify(error="Layanan suara tidak dapat dihubungi. Periksa koneksi dan coba lagi."), 502

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
