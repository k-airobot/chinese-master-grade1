"""녹음 음성의 크기를 고르게 키운다: 목표 -16 LUFS(휴대폰 음성 크기), 튀는 최댓값은 리미터로 -1.4 dB 아래로 누른다."""
import re, subprocess

TARGET, PEAK = -16.0, -1.0

def measure(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'volumedetect,ebur128=framelog=quiet', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    mx = float(re.search(r'max_volume: (-?[\d.]+) dB', r).group(1))
    mean = float(re.search(r'mean_volume: (-?[\d.]+) dB', r).group(1))
    m = re.findall(r'\bI:\s+(-?[\d.]+) LUFS', r)
    i = float(m[-1]) if m else -70.0
    return (i if i > -69 else mean + 1.0), mx

def gain_for(path):
    i, mx = measure(path)
    g = max(0.0, min(TARGET - i, 40.0))
    if i + g < -20:  # 아주 짧은 낱말은 평균 측정이 부정확하다: 최댓값 기준으로 키운다
        g = max(g, PEAK - mx)
    return g

def normalize(src, out):
    """src(wav 또는 mp3)를 크기를 맞춰 mp3(out)로 쓴다. 키운 dB를 돌려준다."""
    g = gain_for(src)
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                             capture_output=True, text=True).stdout or 0)
    pad = ',adelay=300:all=1,apad=pad_dur=0.25' if d < 1.5 else ''  # 짧은 낱말: 휴대폰이 첫소리를 먹지 않게 앞뒤에 쉼
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src, '-af', f'volume={g:.2f}dB,alimiter=limit=0.85:level=false{pad}',
                    '-ac', '1', '-ar', '24000', '-b:a', '48k', out], check=True)
    return g
