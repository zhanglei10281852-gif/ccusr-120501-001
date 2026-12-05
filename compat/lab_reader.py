"""原教研组观测档读取入口。"""
import json
import sys

from astropy.io import fits


def inspect(path):
    with fits.open(path, checksum=True) as record:
        record.verify('exception')
        values = record['SPECTRUM'].data
        mask = record['VALID'].data.astype(bool)
        if len(mask) != len(values) or mask.ndim != 1:
            raise ValueError('光谱有效性数组必须与波段逐项对应')
        return {
            'citation': {k: record[0].header[k] for k in ('EXPID', 'SAMPLEID', 'CALID', 'OBSREV')},
            'observed_bands_nm': [float(n) for n in values['WAVE_NM'][mask]],
            'missing_bands_nm': [float(n) for n in values['WAVE_NM'][~mask]],
            'observation_values': [float(n) for n in values['VALUE'][mask]],
        }


if __name__ == '__main__':
    print(json.dumps(inspect(sys.argv[1]), ensure_ascii=False))
