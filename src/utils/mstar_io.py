import numpy as np
import os

def read_mstar(file_path):
    """
    MSTAR Phoenix 포맷 파일 읽기
    헤더(ASCII) + 데이터(big-endian float32)
    """
    with open(file_path, 'rb') as f:
        # 헤더 파싱 (PhoenixHeaderVer 로 시작)
        header = {}
        while True:
            line = f.readline().decode('ascii', errors='ignore').strip()
            if line == '[EndofPhoenixHeader]':
                break
            if '=' in line:
                key, val = line.split('=', 1)
                header[key.strip()] = val.strip()
        
        # 이미지 크기 추출
        num_rows = int(header['NumberOfRows'])
        num_cols = int(header['NumberOfColumns'])
        
        # 핵심 메타데이터 추출
        target_type  = header.get('TargetType', 'Unknown')
        depression   = float(header.get('DesiredDepression', -1))
        azimuth      = float(header.get('TargetAz', -1))
        
        # 데이터 읽기 (magnitude + phase, big-endian float32)
        data = np.frombuffer(
            f.read(num_rows * num_cols * 2 * 4),
            dtype='>f4'  # big-endian float32
        ).reshape(2, num_rows, num_cols)
        
        magnitude = data[0]  # Amplitude
        phase     = data[1]  # Phase
    
    return {
        'magnitude': magnitude,
        'phase':     phase,
        'header':    header,
        'target':    target_type,
        'depression': depression,
        'azimuth':   azimuth,
        'shape':     (num_rows, num_cols)
    }

# 사용 예시
sample = read_mstar('/data/datasets/MSTAR/raw/T72/HB03787.004')
print(f"Target: {sample['target']}")
print(f"Depression: {sample['depression']}°")
print(f"Azimuth: {sample['azimuth']}°")
print(f"Shape: {sample['shape']}")
print(f"Amplitude range: {sample['magnitude'].min():.2f} ~ {sample['magnitude'].max():.2f}")