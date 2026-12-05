import json
from pathlib import Path
import struct
import unittest
import wave
import zlib

import pymodbus
import serial


FIXTURES = Path(__file__).resolve().parents[1] / 'fixtures'


class LabMedia(unittest.TestCase):
    def test_libraries_and_serial_bytes(self):
        self.assertEqual(pymodbus.__version__, '3.9.2')
        self.assertEqual(serial.VERSION, '3.5')
        stream = (FIXTURES/'spectra.bin').read_bytes()
        setup = json.loads((FIXTURES/'classroom.json').read_text(encoding='utf-8'))
        raw_sounds = set()
        while stream:
            magic,length=struct.unpack_from('<HH',stream)
            self.assertEqual(magic,0x7ca5)
            end=4+length
            self.assertEqual(zlib.crc32(stream[4:end]),struct.unpack_from('<I',stream,end)[0])
            source,boot,shot,tick,start,count=struct.unpack_from('<HHIIHH',stream,4)
            self.assertEqual(length,16+count*2)
            raw_sounds.add((source,boot,shot,tick))
            stream=stream[end+4:]
        self.assertEqual(raw_sounds,{(row['device'], row['boot'], row['shot'], row['local']) for row in setup['frames']})

    def test_media_duration_and_camera_packets(self):
        packets=json.loads((FIXTURES/'camera.json').read_text(encoding='utf-8'))
        self.assertEqual({row['sequence'] for row in packets if row['id']==5},{1})
        self.assertEqual({row['sequence'] for row in packets if row['id']==4},{0,1})
        with wave.open(str(FIXTURES/'clip.wav')) as audio:
            self.assertEqual(audio.getnframes()/audio.getframerate(),18)

    def test_one_shared_probe_cannot_cover_both_full_sessions(self):
        classroom=json.loads((FIXTURES/'classroom.json').read_text(encoding='utf-8'))
        window=classroom['shared']
        duration=2*window['move_ms']+window['recalibrate_ms']+window['full_scan_ms']
        self.assertLess(duration,window['must_return']-window['released_at'])
        self.assertGreater(duration*2,window['must_return']-window['released_at'])
