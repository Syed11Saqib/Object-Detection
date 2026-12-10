# Object-Detection

Video subtitle generator. Upload a video with Hindi speech and get Hindi text, English text, and a 5-point English summary.

The app is in the `video_backend` folder (Django).

## Before you start

- Python 3.12 (newer versions like 3.13 or 3.14 will not work)
- ffmpeg installed (Windows: `winget install ffmpeg`, Mac: `brew install ffmpeg`)
- Internet connection while using the app
- About 3 GB free disk space

## Install

```
git clone https://github.com/Syed11Saqib/Object-Detection.git
cd Object-Detection/video_backend
py -3.12 -m venv venv
venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install Django==5.1.3 SpeechRecognition==3.11.0 googletrans nltk scikit-learn pydub numpy "transformers<5" --no-cache-dir
mkdir media
python manage.py migrate
```

On Mac/Linux, use `python3.12 -m venv venv` and `source venv/bin/activate` instead.

Do not use `requirements.txt`. It is incomplete.

## Run

```
python manage.py runserver
```

Open http://127.0.0.1:8000/

The first start takes a few minutes because it downloads the summary model (over 1 GB).

Next time, just activate the environment (`venv\Scripts\activate`), go to the `video_backend` folder and run `python manage.py runserver`.

## Use

1. Upload a short Hindi video (20 to 30 seconds, MP4 works best)
2. See the Hindi and English text
3. Click the summary button for 5 key points

## If something breaks

- `No module named 'aifc'`: your Python is too new, use 3.12
- `No space left on device`: create the venv on a drive with more space
- `task summarization has been removed`: run `pip install "transformers<5"`
- `can't open file manage.py`: you are in the wrong folder, go into `video_backend`
- `[Unintelligible audio]`: the speech was unclear, try a cleaner video