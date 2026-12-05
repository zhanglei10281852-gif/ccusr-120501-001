"""校内关网后检查原始播放件。"""
import json
from pathlib import Path
import sys
import wave


def inspect(index):
    folder = index.parent
    desc = json.loads(index.read_text(encoding='utf-8'))
    transcript = folder / desc['captions']
    if not transcript.read_text(encoding='utf-8').startswith('WEBVTT\n'):
        raise ValueError('字幕不是 WebVTT')
    with wave.open(str(folder / desc['track']), 'rb') as samples:
        if samples.getframerate() <= 0:
            raise ValueError('音轨采样率无效')
        duration = samples.getnframes() * 1000 // samples.getframerate()
    if duration < desc['until_ms'] - desc['from_ms']:
        raise ValueError('音轨长度不足以支持本地课件')
    return {'duration_ms': duration, 'record': desc['observation'], 'revision': desc['revision']}


if __name__ == '__main__':
    print(json.dumps(inspect(Path(sys.argv[1])),ensure_ascii=False))
