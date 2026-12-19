"""짧은 낱말(한자 1~4자)의 표준어 음성: sherpa-onnx Matcha(baker 표준어 여성 음성) + vocos.
MeloTTS는 한 글자를 뭉개진 잡음으로 만들어서 짧은 낱말은 이 엔진으로 만든다.
한 글자는 앱에 적힌 병음대로 읽도록 사전(lexicon)의 읽기를 바꿔 쓴다."""
import json, os, re, subprocess, unicodedata
import numpy as np, soundfile as sf, sherpa_onnx

HERE = os.path.dirname(os.path.abspath(__file__))
MD = os.environ.get('MATCHA_DIR', os.path.join(HERE, '..', 'models', 'matcha-icefall-zh-baker'))
VOC = os.environ.get('VOCOS', os.path.join(HERE, '..', 'models', 'vocos-22khz-univ.onnx'))
TONES = {'ā': 'a1', 'á': 'a2', 'ǎ': 'a3', 'à': 'a4', 'ē': 'e1', 'é': 'e2', 'ě': 'e3', 'è': 'e4', 'ī': 'i1', 'í': 'i2', 'ǐ': 'i3', 'ì': 'i4',
         'ō': 'o1', 'ó': 'o2', 'ǒ': 'o3', 'ò': 'o4', 'ū': 'u1', 'ú': 'u2', 'ǔ': 'u3', 'ù': 'u4', 'ǖ': 'v1', 'ǘ': 'v2', 'ǚ': 'v3', 'ǜ': 'v4'}

def is_short(t):
    return re.fullmatch(r'[\u4e00-\u9fff]{1,4}', t) is not None

def numbered(py):
    """'cháng' -> 'chang2', 'le' -> 'le', 'lǜ' -> 'lv4'"""
    tone = ''
    s = ''
    for ch in py:
        if ch in TONES:
            s += TONES[ch][0]; tone = TONES[ch][1]
        else:
            s += 'v' if ch == 'ü' else ch
    return s + tone

def _tts(lexicon):
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        matcha=sherpa_onnx.OfflineTtsMatchaModelConfig(acoustic_model=os.path.join(MD, 'model-steps-3.onnx'), vocoder=VOC,
            lexicon=lexicon, tokens=os.path.join(MD, 'tokens.txt'), dict_dir=os.path.join(MD, 'dict')), num_threads=4),
        rule_fsts=','.join(os.path.join(MD, f) for f in ('phone.fst', 'date.fst', 'number.fst')))
    return sherpa_onnx.OfflineTts(cfg)

class ShortTTS:
    def __init__(self):
        lex = os.path.join(MD, 'lexicon.txt')
        tokens = {l.split()[0] for l in open(os.path.join(MD, 'tokens.txt'), encoding='utf-8') if l.split()}
        mono = json.loads(subprocess.run(['node', os.path.join(HERE, 'mono_py.js')], capture_output=True, text=True, check=True).stdout)
        want = {c: numbered(p) for c, p in mono.items()}
        want = {c: p for c, p in want.items() if p in tokens}
        lines, self.changed = [], {}
        for l in open(lex, encoding='utf-8'):
            w = l.split(' ', 1)[0]
            if w in want and l.split()[1:] != [want[w]]:
                self.changed[w] = (l.split()[1:], want[w]); l = f'{w} {want[w]}\n'
            lines.append(l)
        self.mono_lex = '/tmp/lexicon_mono.txt'
        open(self.mono_lex, 'w', encoding='utf-8').writelines(lines)
        self.word = _tts(lex)
        self.mono = _tts(self.mono_lex)

    def to_wav(self, text, wav):
        eng = self.mono if len(text) == 1 else self.word
        a = eng.generate(text, sid=0, speed=0.85)
        x = np.array(a.samples, dtype=np.float32)
        if len(x) < a.sample_rate * 0.15:
            raise RuntimeError('too short: ' + text)
        sf.write(wav, x, a.sample_rate)
