"""Запись реальных кадров UE. 3 камеры по 96 кадров после 48 кадров прогрева."""
from pathlib import Path
import re
import shutil
import subprocess
from PIL import Image
from rookie_gallery import SAVED
from wind_models import OUT


def movie():
    log = (SAVED/'WindClip.log').read_text('utf8',errors='replace')
    dt = re.search(r'CB_WIND frames=288 dt=([\d.]+)',log)
    if not dt or abs(float(dt[1])-1/24)>.0001:
        raise RuntimeError('Проверить частоту симуляции UE')
    exe = shutil.which('ffmpeg') or next(Path(r'F:\ColdBlood\Builds\windtools\imageio_ffmpeg\binaries').glob('ffmpeg*.exe'))
    dest = OUT/'Review'
    dest.mkdir(exist_ok=True,parents=True)
    root = SAVED/'WindClip'
    for i in range(288):
        with Image.open(root/f'{i:04}.png') as im:
            assert im.size==(1280,800)
            im.verify()
    subprocess.run([exe,'-loglevel','error','-y','-framerate','24','-i',root/'%04d.png',
                    '-frames:v','288','-vcodec','libx264','-preset','fast','-crf','15',
                    '-pix_fmt','yuv420p','-movflags','+faststart',dest/'Wind.mp4'],check=True)
    print(dest/'Wind.mp4')


if __name__=='__main__':
    movie()
