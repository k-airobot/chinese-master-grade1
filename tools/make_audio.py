"""tts-texts.json 의 중국어 문장마다 표준어 음성(mp3)을 만들고 audio/index.json 에 목록을 적는다.
GitHub Actions 에서 실행된다 (.github/workflows/audio.yml). 이미 있는 파일은 다시 만들지 않는다."""
import hashlib, json, os, subprocess, sys, time
from melo.api import TTS

texts = json.load(open('tts-texts.json', encoding='utf-8'))
os.makedirs('audio', exist_ok=True)
idx_path = 'audio/index.json'
index = json.load(open(idx_path, encoding='utf-8')) if os.path.exists(idx_path) else {}

model = TTS(language='ZH', device='cpu')
spk = model.hps.data.spk2id['ZH']
made = 0
start = time.time()
budget = float(os.environ.get('AUDIO_BUDGET_MIN', '280')) * 60
for t in texts:
    name = hashlib.sha1(t.encode('utf-8')).hexdigest()[:12] + '.mp3'
    out = os.path.join('audio', name)
    if index.get(t) == name and os.path.exists(out):
        continue
    wav = '/tmp/clip.wav'
    model.tts_to_file(t, spk, wav, speed=0.95, quiet=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-ar', '24000', '-b:a', '48k', out], check=True)
    index[t] = name
    made += 1
    if made % 100 == 0:
        json.dump(index, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(made, 'clips', int(time.time() - start), 's', flush=True)
    if time.time() - start > budget:
        print('time budget reached; run the workflow again to finish')
        break
index = {t: index[t] for t in texts if t in index}
json.dump(index, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(f'made {made}, total {len(index)}')
