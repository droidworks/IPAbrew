#!/usr/bin/env python3
"""
Audio to IPA Phonemes Converter with Speaker Identification

This module converts audio files to IPA phonemes while identifying different speakers.
It uses speaker diarization to segment audio by speaker, then converts each segment
to text and finally to IPA phonemes.
"""

import os
import sys
import logging
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import warnings

# Set espeak library path for phonemizer
if 'PHONEMIZER_ESPEAK_LIBRARY' not in os.environ:
    # Try common espeak library locations
    possible_paths = [
        '/opt/homebrew/lib/libespeak.dylib',  # Homebrew on Apple Silicon
        '/usr/local/lib/libespeak.dylib',     # Homebrew on Intel
        '/opt/homebrew/lib/libespeak-ng.1.dylib',  # espeak-ng
        '/usr/local/lib/libespeak-ng.1.dylib',     # espeak-ng
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            os.environ['PHONEMIZER_ESPEAK_LIBRARY'] = path
            break

import torch
import torchaudio
import numpy as np
from pyannote.audio import Pipeline
from pyannote.core import Segment
import speech_recognition as sr
from phonemizer import phonemize
from phonemizer.separator import Separator
import librosa
import soundfile as sf
from pydub import AudioSegment
from tqdm import tqdm
import click

# Suppress warnings
warnings.filterwarnings("ignore")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioToIPAConverter:
    """Main class for converting audio to IPA phonemes with speaker identification."""
    
    def __init__(self, 
                 huggingface_token: Optional[str] = None,
                 language: str = "en-us",
                 backend: str = "espeak"):
        """
        Initialize the converter.
        
        Args:
            huggingface_token: Hugging Face token for pyannote models
            language: Language code for phonetic transcription
            backend: Backend for phonetic transcription (espeak/espeak-ng)
        """
        self.language = language
        self.backend_name = backend
        self.huggingface_token = huggingface_token
        
        # Initialize components
        self._setup_speaker_diarization()
        self._setup_speech_recognizer()
        self._setup_phonetic_backend()
        
    def _setup_speaker_diarization(self):
        """Initialize speaker diarization pipeline."""
        try:
            if self.huggingface_token:
                self.diarization_pipeline = Pipeline.from_pretrained(
                    "pyannote/speaker-diarization-3.1",
                    use_auth_token=self.huggingface_token
                )
            else:
                # Use a simpler approach without authentication
                logger.warning("No Hugging Face token provided. Using basic speaker diarization.")
                self.diarization_pipeline = None
        except Exception as e:
            logger.warning(f"Could not load speaker diarization model: {e}")
            self.diarization_pipeline = None
    
    def _setup_speech_recognizer(self):
        """Initialize speech recognition."""
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
    def _setup_phonetic_backend(self):
        """Initialize phonetic transcription backend."""
        # We'll use phonemizer directly instead of the backend
        self.phonetic_backend = None
    
    def load_audio(self, audio_path: str) -> Tuple[np.ndarray, int]:
        """
        Load audio file and return waveform and sample rate.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Tuple of (waveform, sample_rate)
        """
        try:
            # Try loading with librosa first (better format support)
            waveform, sample_rate = librosa.load(audio_path, sr=None)
            return waveform, sample_rate
        except Exception as e:
            logger.warning(f"Librosa failed, trying torchaudio: {e}")
            try:
                waveform, sample_rate = torchaudio.load(audio_path)
                return waveform.numpy().squeeze(), sample_rate
            except Exception as e2:
                logger.error(f"Failed to load audio: {e2}")
                raise
    
    def diarize_speakers(self, audio_path: str) -> List[Dict]:
        """
        Perform speaker diarization on audio file.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of speaker segments with start, end, and speaker_id
        """
        if not self.diarization_pipeline:
            logger.warning("Speaker diarization not available. Using single speaker.")
            waveform, sample_rate = self.load_audio(audio_path)
            duration = len(waveform) / sample_rate
            return [{
                'start': 0.0,
                'end': duration,
                'speaker': 'SPEAKER_00'
            }]
        
        try:
            # Perform diarization
            diarization = self.diarization_pipeline(audio_path)
            
            # Convert to list of segments
            segments = []
            for turn, _, speaker in diarization.itertracks(yield_label=True):
                segments.append({
                    'start': turn.start,
                    'end': turn.end,
                    'speaker': speaker
                })
            
            return segments
            
        except Exception as e:
            logger.error(f"Speaker diarization failed: {e}")
            # Fallback to single speaker
            waveform, sample_rate = self.load_audio(audio_path)
            duration = len(waveform) / sample_rate
            return [{
                'start': 0.0,
                'end': duration,
                'speaker': 'SPEAKER_00'
            }]
    
    def extract_audio_segment(self, audio_path: str, start_time: float, end_time: float) -> np.ndarray:
        """
        Extract audio segment from file.
        
        Args:
            audio_path: Path to audio file
            start_time: Start time in seconds
            end_time: End time in seconds
            
        Returns:
            Audio segment as numpy array
        """
        waveform, sample_rate = self.load_audio(audio_path)
        
        start_sample = int(start_time * sample_rate)
        end_sample = int(end_time * sample_rate)
        
        return waveform[start_sample:end_sample]
    
    def speech_to_text(self, audio_segment: np.ndarray, sample_rate: int) -> str:
        """
        Convert audio segment to text using speech recognition.
        
        Args:
            audio_segment: Audio data as numpy array (float32, range [-1, 1])
            sample_rate: Sample rate of audio
            
        Returns:
            Recognized text
        """
        try:
            # Convert float32 audio to 16-bit PCM format
            # First, ensure audio is in [-1, 1] range
            audio_normalized = np.clip(audio_segment, -1.0, 1.0)
            
            # Convert to 16-bit integers
            audio_int16 = (audio_normalized * 32767).astype(np.int16)
            
            # Convert to bytes
            audio_bytes = audio_int16.tobytes()
            
            # Create AudioData object
            audio_data = sr.AudioData(
                audio_bytes,
                sample_rate,
                2  # 16-bit samples (2 bytes per sample)
            )
            
            # Recognize speech
            text = self.recognizer.recognize_google(audio_data)
            return text
            
        except sr.UnknownValueError:
            logger.warning("Could not understand audio segment")
            return ""
        except sr.RequestError as e:
            logger.error(f"Speech recognition service error: {e}")
            return ""
        except Exception as e:
            logger.error(f"Speech recognition failed: {e}")
            return ""
    
    def text_to_ipa(self, text: str) -> str:
        """
        Convert text to IPA phonemes.
        
        Args:
            text: Input text
            
        Returns:
            IPA phoneme string
        """
        if not text.strip():
            return ""
        
        try:
            # Use phonemizer directly to convert text to IPA
            ipa_phonemes = phonemize(
                text,
                language=self.language,
                backend=self.backend_name,
                separator=Separator(phone=" ", word=" | ", syllable=""),
                preserve_punctuation=True,
                with_stress=True
            )
            return ipa_phonemes
            
        except Exception as e:
            logger.error(f"IPA conversion failed: {e}")
            return text  # Return original text as fallback
    
    def convert_audio_to_ipa(self, audio_path: str) -> List[Dict]:
        """
        Convert entire audio file to IPA phonemes with speaker identification.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of segments with speaker, text, and IPA phonemes
        """
        logger.info(f"Processing audio file: {audio_path}")
        
        # Step 1: Speaker diarization
        logger.info("Performing speaker diarization...")
        speaker_segments = self.diarize_speakers(audio_path)
        logger.info(f"Found {len(speaker_segments)} speaker segments")
        
        # Step 2: Process each segment
        results = []
        waveform, sample_rate = self.load_audio(audio_path)
        
        for i, segment in enumerate(tqdm(speaker_segments, desc="Processing segments")):
            logger.info(f"Processing segment {i+1}/{len(speaker_segments)}: "
                       f"Speaker {segment['speaker']} "
                       f"({segment['start']:.2f}s - {segment['end']:.2f}s)")
            
            # Extract audio segment
            audio_segment = self.extract_audio_segment(
                audio_path, 
                segment['start'], 
                segment['end']
            )
            
            # Convert to text
            text = self.speech_to_text(audio_segment, sample_rate)
            
            # Convert to IPA
            ipa_phonemes = self.text_to_ipa(text)
            
            results.append({
                'speaker': segment['speaker'],
                'start_time': segment['start'],
                'end_time': segment['end'],
                'duration': segment['end'] - segment['start'],
                'text': text,
                'ipa_phonemes': ipa_phonemes
            })
            
            logger.info(f"Speaker {segment['speaker']}: '{text}' -> {ipa_phonemes}")
        
        return results
    
    def save_results(self, results: List[Dict], output_path: str):
        """
        Save results to file.
        
        Args:
            results: List of processed segments
            output_path: Path to save results
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("# Audio to IPA Phonemes Conversion Results\n\n")
            
            for i, result in enumerate(results):
                f.write(f"## Segment {i+1}\n")
                f.write(f"**Speaker:** {result['speaker']}\n")
                f.write(f"**Time:** {result['start_time']:.2f}s - {result['end_time']:.2f}s "
                       f"(Duration: {result['duration']:.2f}s)\n")
                f.write(f"**Text:** {result['text']}\n")
                f.write(f"**IPA Phonemes:** {result['ipa_phonemes']}\n\n")
        
        logger.info(f"Results saved to: {output_path}")


@click.command()
@click.argument('audio_file', type=click.Path(exists=True))
@click.option('--output', '-o', default='output_ipa.txt', 
              help='Output file path for IPA results')
@click.option('--language', '-l', default='en-us', 
              help='Language code for phonetic transcription')
@click.option('--hf-token', help='Hugging Face token for speaker diarization')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
def main(audio_file, output, language, hf_token, verbose):
    """Convert audio file to IPA phonemes with speaker identification."""
    
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Initialize converter
        converter = AudioToIPAConverter(
            huggingface_token=hf_token,
            language=language
        )
        
        # Convert audio to IPA
        results = converter.convert_audio_to_ipa(audio_file)
        
        # Save results
        converter.save_results(results, output)
        
        # Print summary
        print(f"\n✅ Conversion completed!")
        print(f"📁 Input: {audio_file}")
        print(f"📄 Output: {output}")
        print(f"👥 Speakers: {len(set(r['speaker'] for r in results))}")
        print(f"📝 Segments: {len(results)}")
        
    except Exception as e:
        logger.error(f"Conversion failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
