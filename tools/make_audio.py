"""tts-texts.json 의 중국어 문장마다 표준어 음성(mp3)을 만들고 audio/index.json 에 목록을 적는다.
GitHub Actions 에서 실행된다 (.github/workflows/audio.yml). 이미 있는 파일은 다시 만들지 않는다.
짧은 낱말(한자 1~4자)은 MeloTTS가 뭉개서 tools/short_tts.py(Matcha)로 만든다: 파일 이름이 'm'으로 시작한다."""
import hashlib, json, os, subprocess, sys, time
from melo.api import TTS
from loud import normalize
from short_tts import ShortTTS, is_short

texts = json.load(open('tts-texts.json', encoding='utf-8'))
os.makedirs('audio', exist_ok=True)
idx_path = 'audio/index.json'
index = json.load(open(idx_path, encoding='utf-8')) if os.path.exists(idx_path) else {}

model = TTS(language='ZH', device='cpu')
spk = model.hps.data.spk2id['ZH']
short = ShortTTS()
made = 0
start = time.time()
budget = float(os.environ.get('AUDIO_BUDGET_MIN', '280')) * 60
for t in texts:
    sh = is_short(t)
    name = ('m' + hashlib.sha1(t.encode('utf-8')).hexdigest()[:11] if sh else hashlib.sha1(t.encode('utf-8')).hexdigest()[:12]) + '.mp3'
    out = os.path.join('audio', name)
    if index.get(t) == name and os.path.exists(out):
        continue
    wav = '/tmp/clip.wav'
    if sh:
        short.to_wav(t, wav)
    else:
        model.tts_to_file(t, spk, wav, speed=0.95, quiet=True)
    normalize(wav, out)  # 크기를 고르게 키워서 mp3로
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
used = set(index.values())  # 목록에서 빠진 옛 파일은 지운다
for f in os.listdir('audio'):
    if f.endswith('.mp3') and f not in used:
        os.remove(os.path.join('audio', f))
print(f'made {made}, total {len(index)}')
