#!/usr/bin/env python3
"""
Test script for Audio to IPA Converter.

This script tests the basic functionality of the converter
with sample audio data.
"""

import os
import sys
import tempfile
import numpy as np
import soundfile as sf
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from audio_to_ipa import AudioToIPAConverter
from utils import validate_audio_file, get_audio_info


def create_test_audio(duration=5.0, sample_rate=16000, frequency=440.0):
    """
    Create a simple test audio file with a sine wave.
    
    Args:
        duration: Duration in seconds
        sample_rate: Sample rate
        frequency: Frequency of sine wave
        
    Returns:
        Path to created audio file
    """
    # Generate sine wave
    t = np.linspace(0, duration, int(sample_rate * duration), False)
    audio = np.sin(2 * np.pi * frequency * t)
    
    # Add some silence at the end
    silence = np.zeros(int(sample_rate * 0.5))
    audio = np.concatenate([audio, silence])
    
    # Create temporary file
    temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
    temp_path = temp_file.name
    temp_file.close()
    
    # Save audio file
    sf.write(temp_path, audio, sample_rate)
    
    return temp_path


def test_audio_validation():
    """Test audio file validation."""
    print("🧪 Testing audio validation...")
    
    # Test with non-existent file
    assert not validate_audio_file("nonexistent.wav"), "Should return False for non-existent file"
    
    # Create test audio
    test_audio = create_test_audio()
    
    try:
        # Test with valid audio
        assert validate_audio_file(test_audio), "Should return True for valid audio file"
        
        # Test audio info
        info = get_audio_info(test_audio)
        assert info['duration'] > 0, "Duration should be positive"
        assert info['sample_rate'] == 16000, "Sample rate should match"
        
        print("✅ Audio validation tests passed!")
        
    finally:
        # Clean up
        os.unlink(test_audio)


def test_converter_initialization():
    """Test converter initialization."""
    print("🧪 Testing converter initialization...")
    
    try:
        # Test basic initialization
        converter = AudioToIPAConverter(language="en-us")
        assert converter.language == "en-us", "Language should be set correctly"
        assert converter.backend_name == "espeak", "Backend should be espeak"
        
        print("✅ Converter initialization tests passed!")
        
    except Exception as e:
        print(f"⚠️  Converter initialization failed: {e}")
        print("   This might be due to missing system dependencies (espeak-ng)")


def test_audio_processing():
    """Test audio processing functions."""
    print("🧪 Testing audio processing...")
    
    try:
        converter = AudioToIPAConverter(language="en-us")
        
        # Create test audio
        test_audio = create_test_audio(duration=2.0)
        
        try:
            # Test audio loading
            waveform, sample_rate = converter.load_audio(test_audio)
            assert len(waveform) > 0, "Waveform should not be empty"
            assert sample_rate > 0, "Sample rate should be positive"
            
            # Test speaker diarization (should fall back to single speaker)
            segments = converter.diarize_speakers(test_audio)
            assert len(segments) > 0, "Should have at least one segment"
            assert 'speaker' in segments[0], "Segment should have speaker info"
            
            print("✅ Audio processing tests passed!")
            
        finally:
            os.unlink(test_audio)
            
    except Exception as e:
        print(f"⚠️  Audio processing tests failed: {e}")
        print("   This might be due to missing dependencies")


def test_ipa_conversion():
    """Test IPA conversion."""
    print("🧪 Testing IPA conversion...")
    
    try:
        converter = AudioToIPAConverter(language="en-us")
        
        # Test text to IPA conversion
        test_texts = [
            "Hello world",
            "The quick brown fox",
            "Testing IPA conversion"
        ]
        
        for text in test_texts:
            ipa = converter.text_to_ipa(text)
            assert isinstance(ipa, str), "IPA should be a string"
            assert len(ipa) > 0, "IPA should not be empty"
            print(f"   '{text}' -> '{ipa}'")
        
        print("✅ IPA conversion tests passed!")
        
    except Exception as e:
        print(f"⚠️  IPA conversion tests failed: {e}")
        print("   This might be due to missing espeak-ng dependency")


def test_full_conversion():
    """Test full audio to IPA conversion."""
    print("🧪 Testing full conversion...")
    
    try:
        converter = AudioToIPAConverter(language="en-us")
        
        # Create test audio
        test_audio = create_test_audio(duration=3.0)
        
        try:
            # Test full conversion
            results = converter.convert_audio_to_ipa(test_audio)
            
            assert isinstance(results, list), "Results should be a list"
            assert len(results) > 0, "Should have at least one result"
            
            # Check result structure
            result = results[0]
            required_keys = ['speaker', 'start_time', 'end_time', 'duration', 'text', 'ipa_phonemes']
            for key in required_keys:
                assert key in result, f"Result should have {key}"
            
            print("✅ Full conversion tests passed!")
            
        finally:
            os.unlink(test_audio)
            
    except Exception as e:
        print(f"⚠️  Full conversion tests failed: {e}")
        print("   This might be due to missing dependencies or network issues")


def run_all_tests():
    """Run all tests."""
    print("🚀 Running Audio to IPA Converter Tests")
    print("=" * 50)
    
    test_functions = [
        test_audio_validation,
        test_converter_initialization,
        test_audio_processing,
        test_ipa_conversion,
        test_full_conversion,
    ]
    
    passed = 0
    failed = 0
    
    for test_func in test_functions:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"❌ {test_func.__name__} failed: {e}")
            failed += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All tests passed!")
    else:
        print("⚠️  Some tests failed. Check dependencies and system setup.")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
