#!/usr/bin/env python3
"""
Example usage of the Audio to IPA converter.

This script demonstrates how to use the AudioToIPAConverter class
for various audio processing tasks.
"""

import os
import sys
from pathlib import Path
import logging

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from audio_to_ipa import AudioToIPAConverter
from utils import (
    validate_audio_file, 
    get_audio_info, 
    create_speaker_summary,
    export_to_json,
    export_to_csv,
    create_visualization
)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def example_basic_usage():
    """Basic usage example."""
    print("=== Basic Usage Example ===")
    
    # Initialize converter
    converter = AudioToIPAConverter(language="en-us")
    
    # Example audio file (you would replace this with your actual file)
    audio_file = "example_audio.wav"
    
    if not os.path.exists(audio_file):
        print(f"❌ Audio file not found: {audio_file}")
        print("Please provide a valid audio file to test the converter.")
        return
    
    # Validate audio file
    if not validate_audio_file(audio_file):
        print(f"❌ Invalid audio file: {audio_file}")
        return
    
    # Get audio information
    audio_info = get_audio_info(audio_file)
    print(f"📊 Audio Info: {audio_info}")
    
    # Convert audio to IPA
    print("🔄 Converting audio to IPA phonemes...")
    results = converter.convert_audio_to_ipa(audio_file)
    
    # Display results
    print(f"\n📝 Results ({len(results)} segments):")
    for i, result in enumerate(results):
        print(f"\n--- Segment {i+1} ---")
        print(f"Speaker: {result['speaker']}")
        print(f"Time: {result['start_time']:.2f}s - {result['end_time']:.2f}s")
        print(f"Text: {result['text']}")
        print(f"IPA: {result['ipa_phonemes']}")
    
    # Create summary
    summary = create_speaker_summary(results)
    print(f"\n📊 Summary:")
    print(f"Total duration: {summary['total_duration']:.2f}s")
    print(f"Unique speakers: {summary['unique_speakers']}")
    print(f"Total segments: {summary['total_segments']}")
    
    # Save results
    converter.save_results(results, "basic_output.txt")
    export_to_json(results, "basic_output.json")
    export_to_csv(results, "basic_output.csv")
    
    print("\n✅ Basic example completed!")


def example_with_speaker_diarization():
    """Example with advanced speaker diarization."""
    print("\n=== Advanced Speaker Diarization Example ===")
    
    # You would need a Hugging Face token for this
    hf_token = os.getenv("HUGGINGFACE_TOKEN")
    
    if not hf_token:
        print("⚠️  No Hugging Face token found. Using basic diarization.")
        print("   Set HUGGINGFACE_TOKEN environment variable for advanced features.")
    
    # Initialize converter with HF token
    converter = AudioToIPAConverter(
        huggingface_token=hf_token,
        language="en-us"
    )
    
    audio_file = "multi_speaker_audio.wav"
    
    if not os.path.exists(audio_file):
        print(f"❌ Audio file not found: {audio_file}")
        return
    
    # Convert with advanced diarization
    results = converter.convert_audio_to_ipa(audio_file)
    
    # Create visualization
    create_visualization(results, "speaker_timeline.png")
    
    print("✅ Advanced example completed!")


def example_batch_processing():
    """Example of batch processing multiple files."""
    print("\n=== Batch Processing Example ===")
    
    converter = AudioToIPAConverter(language="en-us")
    
    # List of audio files to process
    audio_files = [
        "audio1.wav",
        "audio2.mp3",
        "audio3.m4a"
    ]
    
    for audio_file in audio_files:
        if os.path.exists(audio_file):
            print(f"\n🔄 Processing: {audio_file}")
            
            try:
                results = converter.convert_audio_to_ipa(audio_file)
                
                # Save results with unique filename
                base_name = Path(audio_file).stem
                output_file = f"{base_name}_ipa_results.txt"
                converter.save_results(results, output_file)
                
                print(f"✅ Completed: {audio_file} -> {output_file}")
                
            except Exception as e:
                print(f"❌ Failed to process {audio_file}: {e}")
        else:
            print(f"⚠️  File not found: {audio_file}")
    
    print("\n✅ Batch processing completed!")


def example_custom_language():
    """Example with different languages."""
    print("\n=== Multi-Language Example ===")
    
    # Different language configurations
    languages = {
        "en-us": "English (US)",
        "es": "Spanish",
        "fr": "French",
        "de": "German"
    }
    
    audio_file = "multilingual_audio.wav"
    
    if not os.path.exists(audio_file):
        print(f"❌ Audio file not found: {audio_file}")
        return
    
    for lang_code, lang_name in languages.items():
        print(f"\n🔄 Processing with {lang_name} ({lang_code})...")
        
        try:
            converter = AudioToIPAConverter(language=lang_code)
            results = converter.convert_audio_to_ipa(audio_file)
            
            # Save language-specific results
            output_file = f"ipa_results_{lang_code}.txt"
            converter.save_results(results, output_file)
            
            print(f"✅ {lang_name} processing completed!")
            
        except Exception as e:
            print(f"❌ Failed to process with {lang_name}: {e}")


def main():
    """Run all examples."""
    print("🎵 Audio to IPA Converter - Example Usage")
    print("=" * 50)
    
    # Check if we have any audio files
    audio_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.ogg']
    audio_files = []
    
    for ext in audio_extensions:
        audio_files.extend(Path('.').glob(f'*{ext}'))
    
    if not audio_files:
        print("⚠️  No audio files found in current directory.")
        print("   Please add some audio files (.wav, .mp3, .m4a, .flac, .ogg) to test the converter.")
        print("\n   Example files you can use:")
        print("   - example_audio.wav")
        print("   - multi_speaker_audio.wav")
        print("   - multilingual_audio.wav")
        return
    
    print(f"📁 Found {len(audio_files)} audio file(s):")
    for file in audio_files:
        print(f"   - {file}")
    
    # Run examples
    try:
        example_basic_usage()
        example_with_speaker_diarization()
        example_batch_processing()
        example_custom_language()
        
        print("\n🎉 All examples completed successfully!")
        print("\n📚 Next steps:")
        print("   1. Install dependencies: pip install -r requirements.txt")
        print("   2. Add your audio files to the directory")
        print("   3. Run: python audio_to_ipa.py your_audio_file.wav")
        print("   4. Check the generated output files")
        
    except Exception as e:
        logger.error(f"Example execution failed: {e}")
        print(f"\n❌ Error: {e}")
        print("   Make sure you have installed all dependencies.")


if __name__ == "__main__":
    main()
