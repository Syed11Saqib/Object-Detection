# Object-Detection
# Object-Detection

A video subtitle generator. You upload a video with Hindi speech, and the app:

1. Pulls the audio out of the video
2. Turns the Hindi speech into Hindi text
3. Translates it to English
4. Shows the video with both texts, and can write a 5-point English summary

The working app is in the `video_backend` folder (Django). The `flask_frontend` folder is an early draft and is not used.

---

## What you need first

- **Python 3.12** (tested on 3.12; newer versions like 3.13/3.14 do not work because a library, `aifc`, was removed from Python)
- **ffmpeg** installed and available in the terminal
  - Windows: `winget install ffmpeg`
  - Mac: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`
- **Internet connection** every time you use the app (speech recognition and translation use Google's online services)
- About **3 GB of free disk space** (packages plus the summary model)

Check that both work:

```
py -3.12 --version
ffmpeg -version
```

(On Mac/Linux use `python3.12 --version`.)

---

## Install

### 1. Get the code

```
git clone https://github.com/Syed11Saqib/Object-Detection.git
cd Object-Detection/video_backend
```

### 2. Make a virtual environment and switch it on

Windows:

```
py -3.12 -m venv venv
venv\Scripts\activate
```

Mac/Linux:

```
python3.12 -m venv venv
source venv/bin/activate
```

If your project drive is low on space, create the environment on another drive instead, for example `py -3.12 -m venv C:\ocr-venv` and activate it with `C:\ocr-venv\Scripts\activate`.

### 3. Install the packages

Do not use `requirements.txt`. It is incomplete and saved in a format pip can choke on. Use these commands instead.

First, the small CPU version of PyTorch:

```
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

Then everything else:

```
pip install Django==5.1.3 SpeechRecognition==3.11.0 googletrans nltk scikit-learn pydub numpy "transformers<5" --no-cache-dir
```

The `transformers<5` part matters. Version 5 removed the summarization feature this app uses.

### 4. Create the media folder

```
mkdir media
```

### 5. Set up the database

```
python manage.py migrate
```

---

## Fix three lines in `video_processor/views.py`

Newer `googletrans` and ffmpeg behave differently from what the original code expects. Make these three edits (skip any that are already done):

**1.** Add this line at the very top of the file:

```python
import asyncio
```

**2.** Find:

```python
translation = translator.translate(text_hindi, src='hi', dest='en')
```

and change it to:

```python
translation = asyncio.run(translator.translate(text_hindi, src='hi', dest='en'))
```

**3.** Find the line starting with `command = f"ffmpeg -i` and add `-y`:

```python
command = f"ffmpeg -y -i {temp_path} -q:a 0 -map a {audio_file}"
```

The `-y` tells ffmpeg to overwrite old files without asking.

---

## Run

Make sure you are inside the `video_backend` folder (the one that contains `manage.py`) and the environment is switched on, then:

```
python manage.py runserver
```

Wait until you see `Starting development server at http://127.0.0.1:8000/`, then open that link in your browser.

The **first start takes a few minutes** because it downloads the summary model (over 1 GB). After that it starts much faster.

### Next time you want to run it

```
venv\Scripts\activate
cd path\to\Object-Detection\video_backend
python manage.py runserver
```

You only install once.

---

## How to use it

1. Open http://127.0.0.1:8000/
2. Upload a short video (about 20 to 30 seconds, MP4) where someone speaks clear Hindi
3. Wait for the result page, which shows the video, the Hindi text and the English text
4. Click the summary button to get 5 key points

---

## Troubleshooting

| What you see | What it means | Fix |
|---|---|---|
| `No module named 'aifc'` | Python is too new | Use Python 3.12 and make a fresh environment |
| `No space left on device` | The drive is full | Create the environment on a drive with space; use the CPU-only torch command above |
| `The task summarization has been removed from transformers` | transformers version 5 is installed | `pip install "transformers<5"` |
| `'coroutine' object has no attribute 'text'` | The googletrans fix is missing | Apply edit 2 in the section above |
| ffmpeg asks `Overwrite? [y/N]` and the page hangs | The `-y` fix is missing | Apply edit 3 in the section above |
| `can't open file ... manage.py` | You are in the wrong folder | `cd` into `video_backend` (the folder with `manage.py`) |
| `[Unintelligible audio]` in the result | The speech was noisy or unclear | Try a cleaner recording |
| ffmpeg error on the result page | ffmpeg is not installed or not found | Install ffmpeg, then open a new terminal |

---

## Tech stack

- Python 3.12, Django 5.1, SQLite
- HTML, CSS and JavaScript (Django templates)
- ffmpeg and pydub for audio
- SpeechRecognition (Google's free speech service) for Hindi speech to text
- googletrans for Hindi to English
- Hugging Face `transformers` with PyTorch, using the `facebook/bart-large-cnn` model for summaries
- NLTK for splitting text into sentences

## Notes

- The summary model loads when the server starts, so starting the server is slow.
- `DEBUG = True` and the secret key in `settings.py` are for local use only. Change them before putting the app on the internet.