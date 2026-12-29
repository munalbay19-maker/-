# «Марста өркениет құру» — 3D Shorts

Қазақша дыбысталған тік 3D-видео (1080×1920, 24 fps, ~46 с). Барлық модель, анимация, музыка және дыбыс эффектісі кодпен жасалған; диктор дауысы — ашық Piper `kk_KZ-issai-high` моделі.

- `mars-shorts.mp4` — дайын видео
- `src/script.json` — мәтін мен субтитр (`*сары сөз*`)
- `src/lib.py`, `src/props.py`, `src/scenes.py` — Blender сахналары
- `src/voice.py` → `timeline.py` → `render_all.sh` → `audio.py` → `compose.py` — жинау реті

## Қайта жинау

```bash
pip install bpy==5.3.1 piper-tts onnx pillow numpy scipy pyloudnorm   # Python 3.13, ffmpeg керек
cd src
python voice.py issai.onnx 0 ../build/voice 1.07    # model: huggingface.co/rhasspy/piper-voices (kk/kk_KZ/issai/high)
python timeline.py ../build/voice
./render_all.sh python "$PWD/../build/frames" 648 6 # 4 ядрода ~1,5 сағат; тоқтаса, жалғастыра береді
python audio.py ../build/voice ../build/mix.wav
python compose.py ../build/frames ../build/mix.wav ../mars-shorts.mp4
```

Мәтінді өзгертсең, анимация сәттері (`cues.json`) мен субтитр уақыты дауысқа қарай автоматты түрде қайта есептеледі.

## Лицензиялар

Дауыс: ISSAI KazakhTTS2 деректері, CC BY 4.0 (атын атау керек). Шрифт: Rubik, SIL OFL 1.1.
