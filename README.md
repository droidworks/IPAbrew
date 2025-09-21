# Audio to IPA Phonemes Converter

A brewy Python tool that converts audio files to International Phonetic Alphabet (IPA) phonemes while identifying different speakers. This tool combines speaker diarization, speech recognition, and phonetic transcription to provide detailed phonetic analysis of multi-speaker audio content. This tool was borne from a need to perform linguistic analysis of English spoken as ESL or native, across diverse age ranges.

## Features

- 🎵 **Multi-format Audio Support**: Works with WAV, MP3, M4A, FLAC, and other common audio formats
- 👥 **Speaker Diarization**: Automatically identifies and segments different speakers
- 🗣️ **Speech Recognition**: Converts speech to text using Google's speech recognition API
- 🔤 **IPA Phoneme Conversion**: Transforms text into International Phonetic Alphabet phonemes
- 📊 **Multiple Output Formats**: Export results as text, JSON, CSV, or visualizations
- 🌍 **Multi-language Support**: Supports multiple languages for phonetic transcription
- ⚡ **Batch Processing**: Process multiple audio files at once
- 📈 **Speaker Analysis**: Detailed statistics and timeline visualizations

## Installation

### Prerequisites

- Python 3.8 or higher
- FFmpeg (for audio format conversion)
- espeak-ng (for phonetic transcription)

### System Dependencies

#### macOS
```bash
# Install FFmpeg
brew install ffmpeg

# Install espeak-ng
brew install espeak-ng
```

#### Ubuntu/Debian
```bash
# Install FFmpeg
sudo apt update
sudo apt install ffmpeg

# Install espeak-ng
sudo apt install espeak-ng
```

#### Windows
1. Download FFmpeg from https://ffmpeg.org/download.html
2. Download espeak-ng from https://github.com/espeak-ng/espeak-ng/releases
3. Add both to your system PATH

### Python Dependencies

```bash
# Clone or download the project
cd /path/to/your/project

# Install Python dependencies
pip install -r requirements.txt
```

### Optional: Hugging Face Token (for advanced speaker diarization)

For better speaker diarization, you can use Hugging Face models:

1. Create a Hugging Face account at https://huggingface.co
2. Generate a token at https://huggingface.co/settings/tokens
3. Set the token as an environment variable:
   ```bash
   export HUGGINGFACE_TOKEN="your_token_here"
   ```

## Quick Start

### Basic Usage

```bash
# Convert a single audio file
python audio_to_ipa.py audio_file.wav

# Specify output file
python audio_to_ipa.py audio_file.wav -o my_results.txt

# Use different language
python audio_to_ipa.py audio_file.wav -l es  # Spanish

# Enable verbose logging
python audio_to_ipa.py audio_file.wav -v
```

### Programmatic Usage

```python
from audio_to_ipa import AudioToIPAConverter

# Initialize converter
converter = AudioToIPAConverter(language="en-us")

# Convert audio to IPA
results = converter.convert_audio_to_ipa("audio_file.wav")

# Save results
converter.save_results(results, "output.txt")

# Print results
for result in results:
    print(f"Speaker: {result['speaker']}")
    print(f"Text: {result['text']}")
    print(f"IPA: {result['ipa_phonemes']}")
```

## Usage Examples

### Example 1: Basic Conversion

```python
from audio_to_ipa import AudioToIPAConverter

converter = AudioToIPAConverter()
results = converter.convert_audio_to_ipa("conversation.wav")

# Results contain:
# - speaker: Speaker identifier
# - start_time: Start time in seconds
# - end_time: End time in seconds
# - text: Recognized text
# - ipa_phonemes: IPA phoneme representation
```

### Example 2: Multi-language Support

```python
# English
converter_en = AudioToIPAConverter(language="en-us")
results_en = converter_en.convert_audio_to_ipa("english_audio.wav")

# Spanish
converter_es = AudioToIPAConverter(language="es")
results_es = converter_es.convert_audio_to_ipa("spanish_audio.wav")

# French
converter_fr = AudioToIPAConverter(language="fr")
results_fr = converter_fr.convert_audio_to_ipa("french_audio.wav")
```

### Example 3: Batch Processing

```python
import os
from pathlib import Path

converter = AudioToIPAConverter()

audio_files = ["file1.wav", "file2.mp3", "file3.m4a"]

for audio_file in audio_files:
    if os.path.exists(audio_file):
        results = converter.convert_audio_to_ipa(audio_file)
        output_file = f"{Path(audio_file).stem}_ipa.txt"
        converter.save_results(results, output_file)
```

### Example 4: Advanced Analysis

```python
from utils import create_speaker_summary, export_to_json, create_visualization

# Convert audio
converter = AudioToIPAConverter()
results = converter.convert_audio_to_ipa("meeting.wav")

# Create speaker summary
summary = create_speaker_summary(results)
print(f"Total speakers: {summary['unique_speakers']}")
print(f"Total duration: {summary['total_duration']:.2f}s")

# Export to different formats
export_to_json(results, "results.json")
export_to_csv(results, "results.csv")

# Create visualization
create_visualization(results, "speaker_timeline.png")
```

## Command Line Interface

```bash
# Basic usage
python audio_to_ipa.py INPUT_AUDIO_FILE

# Options
python audio_to_ipa.py INPUT_AUDIO_FILE [OPTIONS]

Options:
  -o, --output TEXT     Output file path [default: output_ipa.txt]
  -l, --language TEXT   Language code [default: en-us]
  --hf-token TEXT       Hugging Face token for speaker diarization
  -v, --verbose         Enable verbose logging
  --help                Show this message and exit
```

## Supported Languages

The tool supports phonetic transcription for many languages:

- **English**: `en-us`, `en-gb`
- **Spanish**: `es`
- **French**: `fr`
- **German**: `de`
- **Italian**: `it`
- **Portuguese**: `pt`
- **Russian**: `ru`
- **Chinese**: `zh`
- **Japanese**: `ja`
- **Korean**: `ko`

For a complete list, see the [espeak-ng documentation](https://github.com/espeak-ng/espeak-ng).

## Output Formats

### Text Output
```
# Audio to IPA Phonemes Conversion Results

## Segment 1
**Speaker:** SPEAKER_00
**Time:** 0.00s - 5.23s (Duration: 5.23s)
**Text:** Hello, how are you today?
**IPA Phonemes:** həˈloʊ haʊ ɑr ju təˈdeɪ

## Segment 2
**Speaker:** SPEAKER_01
**Time:** 5.23s - 8.45s (Duration: 3.22s)
**Text:** I'm doing well, thank you.
**IPA Phonemes:** aɪm ˈduɪŋ wɛl θæŋk ju
```

### JSON Output
```json
[
  {
    "speaker": "SPEAKER_00",
    "start_time": 0.0,
    "end_time": 5.23,
    "duration": 5.23,
    "text": "Hello, how are you today?",
    "ipa_phonemes": "həˈloʊ haʊ ɑr ju təˈdeɪ"
  }
]
```

### CSV Output
```csv
Speaker,Start_Time,End_Time,Duration,Text,IPA_Phonemes
SPEAKER_00,0.0,5.23,5.23,"Hello, how are you today?",həˈloʊ haʊ ɑr ju təˈdeɪ
```

## Troubleshooting

### Common Issues

1. **"espeak-ng not found"**
   - Install espeak-ng system dependency
   - Make sure it's in your PATH

2. **"No module named 'pyannote'"**
   - Install with: `pip install pyannote.audio`
   - You may need a Hugging Face token

3. **"Audio file not supported"**
   - Install FFmpeg for format conversion
   - Try converting to WAV format first

4. **"Speech recognition failed"**
   - Check internet connection (Google API requires internet)
   - Try with shorter audio segments
   - Ensure audio quality is good

5. **"Speaker diarization not working"**
   - Set HUGGINGFACE_TOKEN environment variable
   - Or use without advanced diarization (will treat as single speaker)

### Performance Tips

1. **For long audio files**: The tool automatically splits long audio into chunks
2. **For better accuracy**: Use high-quality audio with clear speech
3. **For faster processing**: Use WAV format instead of compressed formats
4. **For multiple speakers**: Ensure speakers are clearly separated in time

## API Reference

### AudioToIPAConverter

Main class for audio to IPA conversion.

#### `__init__(huggingface_token=None, language="en-us", backend="espeak")`

Initialize the converter.

- `huggingface_token`: Optional HF token for advanced speaker diarization
- `language`: Language code for phonetic transcription
- `backend`: Backend for phonetic transcription

#### `convert_audio_to_ipa(audio_path: str) -> List[Dict]`

Convert audio file to IPA phonemes with speaker identification.

- `audio_path`: Path to audio file
- Returns: List of segments with speaker, text, and IPA data

#### `save_results(results: List[Dict], output_path: str)`

Save results to text file.

- `results`: List of processed segments
- `output_path`: Path to save results

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is open source. Please check the license file for details.

## Acknowledgments

- [pyannote.audio](https://github.com/pyannote/pyannote-audio) for speaker diarization
- [phonemizer](https://github.com/bootphon/phonemizer) for phonetic transcription
- [espeak-ng](https://github.com/espeak-ng/espeak-ng) for text-to-speech synthesis
- [SpeechRecognition](https://github.com/Uberi/speech_recognition) for speech-to-text
- [Google Speech API](https://cloud.google.com/speech-to-text) for speech recognition

## Support

If you encounter any issues or have questions:

1. Check the troubleshooting section above
2. Look at the example usage files
3. Create an issue with detailed information about your problem
4. Include your system information and error messages

---

**Happy phonetic analysis! 🎵🔤**
