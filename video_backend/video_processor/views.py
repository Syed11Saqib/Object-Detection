import asyncio
from django.shortcuts import render
from django.http import JsonResponse
from django.core.files.storage import FileSystemStorage
import speech_recognition as sr
import os
import re
import subprocess  # to call ffmpeg for audio extraction
from googletrans import Translator  # Import the Translator class
from sklearn.feature_extraction.text import TfidfVectorizer
from nltk.corpus import stopwords
from django.http import HttpResponse
from collections import Counter
from transformers import pipeline
import string
import numpy as np
import nltk
import pydub
import heapq
# Home view (optional)

nltk.download('punkt')
nltk.download('stopwords')
def index(request):
    return HttpResponse("Welcome to the homepage!")

# video_backend/video_processor/views.py
from django.shortcuts import render

def home(request):
    return render(request, 'index.html')

# Handle the video file upload and subtitle generation
def process_video(request):
    if request.method == 'POST' and request.FILES.get('video'):
        video_file = request.FILES['video']

        # Save video to the server using Django's FileSystemStorage
        fs = FileSystemStorage(location='media')
        video_filename = fs.save(video_file.name, video_file)
        video_url = fs.url(video_filename)  # URL for the saved video

        # Create temporary paths for audio extraction and video
        temp_path = os.path.join('media', 'temp_video.mp4')
        audio_file = os.path.join('media', 'temp_audio.wav')

        # Save the video file temporarily
        with open(temp_path, 'wb+') as f:
            for chunk in video_file.chunks():
                f.write(chunk)

        # Convert video to audio using ffmpeg
        command = f"ffmpeg -y -i {temp_path} -q:a 0 -map a {audio_file}"
        subprocess.call(command, shell=True)

        recognizer = sr.Recognizer()

        def split_audio(file_path, chunk_duration=30):
            """Splits the audio into chunks for processing."""
            from pydub import AudioSegment
            from pydub.utils import make_chunks
            
            audio = AudioSegment.from_wav(file_path)
            chunks = make_chunks(audio, chunk_duration * 1000)  # chunk_duration in seconds
            chunk_paths = []

            for i, chunk in enumerate(chunks):
                chunk_name = f"media/temp_chunk_{i}.wav"
                chunk.export(chunk_name, format="wav")
                chunk_paths.append(chunk_name)
            return chunk_paths

        try:
            # Split the audio into smaller chunks
            chunk_paths = split_audio(audio_file)

            # Process each chunk to generate subtitles
            hindi_texts = []
            for chunk_path in chunk_paths:
                with sr.AudioFile(chunk_path) as source:
                    audio_data = recognizer.record(source)
                    try:
                        hindi_text = recognizer.recognize_google(audio_data, language='hi-IN')
                        hindi_texts.append(hindi_text)
                    except sr.UnknownValueError:
                        hindi_texts.append("[Unintelligible audio]")
                    except sr.RequestError as e:
                        hindi_texts.append(f"[API error: {e}]")

                # Remove the chunk after processing
                os.remove(chunk_path)

            # Combine all chunks into a single text
            text_hindi = " ".join(hindi_texts)

            # Translate Hindi text to English
            translator = Translator()
            translation = asyncio.run(translator.translate(text_hindi, src='hi', dest='en'))
            text_english = translation.text

            # Render the result page with both Hindi and English subtitles
            return render(request, 'result.html', {
                'subtitles_hindi': text_hindi,
                'subtitles_english': text_english,
                'video_url': video_url,
            })

        except Exception as e:
            # Clean up temporary files
            if os.path.exists(temp_path):
                os.remove(temp_path)
            if os.path.exists(audio_file):
                os.remove(audio_file)
            return render(request, 'result.html', {
                'error': str(e)
            })

    return render(request, 'result.html', {
        'error': 'Invalid request method or missing file'
    })


# Initialize the Hugging Face summarization pipeline
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def generate_summary_with_huggingface(text, max_length=150, min_length=40, num_points=5):
    """
    Use Hugging Face's BART model to extract the most important sentences.
    """
    try:
        # Generate the summary using Hugging Face summarization model
        summary_output = summarizer(text, max_length=max_length, min_length=min_length, do_sample=False)

        # Extracted summary text
        summary_text = summary_output[0]["summary_text"]

        # Tokenize the summary into sentences
        summary_sentences = nltk.sent_tokenize(summary_text)

        # Ensure at least `num_points` are selected
        if len(summary_sentences) < num_points:
            num_points = len(summary_sentences)  # Use all sentences if fewer than requested

        return [f"- {sentence.strip()}" for sentence in summary_sentences[:num_points]]

    except Exception as e:
        # Return an error message if summarization fails
        return [f"Error in generating summary: {str(e)}"]


def generate_summary(request):
    if request.method == 'POST':
        english_text = request.POST.get('subtitles_english', '')

        if not english_text:
            return render(request, 'summary.html', {'error': 'No subtitles provided.'})

        try:
            # Generate summary with at least 5 key points
            summary_points = generate_summary_with_huggingface(english_text, num_points=5)

        except Exception as e:
            summary_points = [f"Error in generating summary: {str(e)}"]

        return render(request, 'summary.html', {'summary_points': summary_points})
