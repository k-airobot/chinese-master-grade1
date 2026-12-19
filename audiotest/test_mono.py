"""한 글자 음성 생성 방법 비교 실험: 방법마다 mp3를 만들고 Whisper로 알아듣는지 채점한다."""
import os, sys, json, re, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, 'tools')
from melo.api import TTS
from loud import normalize
import whisper
from pypinyin import lazy_pinyin, Style

CH = '停列谁养摘绞盈喷赚钩搬咬贻爱昔坚迟我天拍登局眨砌写田了懒心古浑膜升予骑药残怜抵铁'
model = TTS(language='ZH', device='cpu'); spk = model.hps.data.spk2id['ZH']
asr = whisper.load_model('small')
os.makedirs('audiotest/out', exist_ok=True)

def last_segment(wav):
    x, sr = sf.read(wav); h = int(sr * 0.01)
    r = np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0, len(x)-h, h)])
    v = r > r.max() * 0.08
    idx = np.where(v)[0]
    # 가장 긴 무음 구간 뒤부터 끝까지
    gaps = [(idx[k+1]-idx[k], k) for k in range(len(idx)-1)]
    g, k = max(gaps)
    s = max(0, idx[k+1] - 5) * h
    sf.write(wav, x[s:], sr)

V = {
 'A_cur':   lambda c: (c, dict(speed=0.95), False),
 'B_period':lambda c: (c+'。', dict(speed=0.95), False),
 'C_slow':  lambda c: (c+'。', dict(speed=0.75), False),
 'D_calm':  lambda c: (c+'。', dict(speed=0.85, noise_scale=0.3, noise_scale_w=0.4, sdp_ratio=0.0), False),
 'E_dupcut':lambda c: (c+'，'+c+'。', dict(speed=0.9), True),
 'F_dup':   lambda c: (c+'，'+c+'。', dict(speed=0.9), False),
}
def py(s, tone=True):
    return lazy_pinyin(s, style=Style.TONE3 if tone else Style.NORMAL, neutral_tone_with_five=True)
res = {k: [0, 0] for k in V}; lines = []
for c in CH:
    tgt = py(c)[0]; row = [c, tgt]
    for k, f in V.items():
        text, kw, cut = f(c)
        wav = '/tmp/v.wav'
        model.tts_to_file(text, spk, wav, quiet=True, **kw)
        if cut: last_segment(wav)
        out = f'audiotest/out/{k}_{c}.mp3'; normalize(wav, out)
        t = asr.transcribe(out, language='zh', fp16=False, initial_prompt='以下是普通话的单字。')['text']
        han = re.findall(r'[\u4e00-\u9fff]', t)
        got = py(''.join(han)) if han else []
        ok_t = tgt in got; ok_s = tgt[:-1] in [g[:-1] for g in got] if got else False
        res[k][0] += ok_t; res[k][1] += ok_s
        row.append(f'{k}:{t.strip()}{"✓" if ok_t else ("~" if ok_s else "✗")}')
    lines.append(' | '.join(row)); print(lines[-1], flush=True)
summ = [f'{k}: tone-exact {a}/{len(CH)}, syllable {b}/{len(CH)}' for k, (a, b) in res.items()]
open('audiotest/report.txt', 'w').write('\n'.join(summ + [''] + lines))
print('\n'.join(summ))
