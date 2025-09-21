"""
Utility functions for audio processing and IPA conversion.
"""

import os
import logging
from pathlib import Path
from typing import List, Dict, Optional
import numpy as np
import librosa
import soundfile as sf

logger = logging.getLogger(__name__)


def validate_audio_file(file_path: str) -> bool:
    """
    Validate that the audio file exists and is readable.
    
    Args:
        file_path: Path to audio file
        
    Returns:
        True if valid, False otherwise
    """
    if not os.path.exists(file_path):
        logger.error(f"Audio file not found: {file_path}")
        return False
    
    try:
        # Try to load the file to check if it's valid
        librosa.load(file_path, sr=None, duration=1.0)
        return True
    except Exception as e:
        logger.error(f"Invalid audio file {file_path}: {e}")
        return False


def get_audio_info(file_path: str) -> Dict:
    """
    Get information about an audio file.
    
    Args:
        file_path: Path to audio file
        
    Returns:
        Dictionary with audio information
    """
    try:
        info = sf.info(file_path)
        return {
            'duration': info.duration,
            'sample_rate': info.samplerate,
            'channels': info.channels,
            'format': info.format,
            'subtype': info.subtype
        }
    except Exception as e:
        logger.error(f"Could not get audio info: {e}")
        return {}


def normalize_audio(audio: np.ndarray) -> np.ndarray:
    """
    Normalize audio to prevent clipping and improve quality.
    
    Args:
        audio: Audio data as numpy array
        
    Returns:
        Normalized audio data
    """
    # Normalize to [-1, 1] range
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        return audio / max_val
    return audio


def resample_audio(audio: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
    """
    Resample audio to target sample rate.
    
    Args:
        audio: Audio data as numpy array
        orig_sr: Original sample rate
        target_sr: Target sample rate
        
    Returns:
        Resampled audio data
    """
    if orig_sr == target_sr:
        return audio
    
    return librosa.resample(audio, orig_sr=orig_sr, target_sr=target_sr)


def split_long_audio(audio: np.ndarray, sample_rate: int, max_duration: float = 30.0) -> List[np.ndarray]:
    """
    Split long audio into chunks for processing.
    
    Args:
        audio: Audio data as numpy array
        sample_rate: Sample rate
        max_duration: Maximum duration per chunk in seconds
        
    Returns:
        List of audio chunks
    """
    chunk_samples = int(max_duration * sample_rate)
    chunks = []
    
    for i in range(0, len(audio), chunk_samples):
        chunk = audio[i:i + chunk_samples]
        if len(chunk) > 0:
            chunks.append(chunk)
    
    return chunks


def format_time(seconds: float) -> str:
    """
    Format time in seconds to MM:SS format.
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted time string
    """
    minutes = int(seconds // 60)
    seconds = int(seconds % 60)
    return f"{minutes:02d}:{seconds:02d}"


def create_speaker_summary(results: List[Dict]) -> Dict:
    """
    Create a summary of speakers and their contributions.
    
    Args:
        results: List of processed segments
        
    Returns:
        Summary dictionary
    """
    speaker_stats = {}
    total_duration = 0
    
    for result in results:
        speaker = result['speaker']
        duration = result['duration']
        text = result['text']
        
        if speaker not in speaker_stats:
            speaker_stats[speaker] = {
                'segments': 0,
                'total_duration': 0.0,
                'total_text_length': 0,
                'words': 0
            }
        
        speaker_stats[speaker]['segments'] += 1
        speaker_stats[speaker]['total_duration'] += duration
        speaker_stats[speaker]['total_text_length'] += len(text)
        speaker_stats[speaker]['words'] += len(text.split())
        total_duration += duration
    
    return {
        'speakers': speaker_stats,
        'total_duration': total_duration,
        'total_segments': len(results),
        'unique_speakers': len(speaker_stats)
    }


def export_to_json(results: List[Dict], output_path: str):
    """
    Export results to JSON format.
    
    Args:
        results: List of processed segments
        output_path: Path to save JSON file
    """
    import json
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    logger.info(f"Results exported to JSON: {output_path}")


def export_to_csv(results: List[Dict], output_path: str):
    """
    Export results to CSV format.
    
    Args:
        results: List of processed segments
        output_path: Path to save CSV file
    """
    import csv
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Speaker', 'Start_Time', 'End_Time', 'Duration', 'Text', 'IPA_Phonemes'])
        
        for result in results:
            writer.writerow([
                result['speaker'],
                result['start_time'],
                result['end_time'],
                result['duration'],
                result['text'],
                result['ipa_phonemes']
            ])
    
    logger.info(f"Results exported to CSV: {output_path}")


def create_visualization(results: List[Dict], output_path: str):
    """
    Create a visualization of speaker timeline.
    
    Args:
        results: List of processed segments
        output_path: Path to save visualization
    """
    try:
        import matplotlib.pyplot as plt
        import matplotlib.patches as patches
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Get unique speakers and assign colors
        speakers = list(set(r['speaker'] for r in results))
        colors = plt.cm.Set3(np.linspace(0, 1, len(speakers)))
        speaker_colors = dict(zip(speakers, colors))
        
        # Plot segments
        y_pos = 0
        for i, result in enumerate(results):
            speaker = result['speaker']
            start = result['start_time']
            duration = result['duration']
            
            rect = patches.Rectangle(
                (start, y_pos), duration, 0.8,
                linewidth=1, edgecolor='black',
                facecolor=speaker_colors[speaker],
                alpha=0.7
            )
            ax.add_patch(rect)
            
            # Add text label
            ax.text(start + duration/2, y_pos + 0.4, speaker,
                   ha='center', va='center', fontsize=8)
        
        ax.set_xlabel('Time (seconds)')
        ax.set_ylabel('Speaker')
        ax.set_title('Speaker Timeline')
        ax.set_ylim(-0.5, 1.5)
        
        # Add legend
        legend_elements = [patches.Patch(color=color, label=speaker) 
                          for speaker, color in speaker_colors.items()]
        ax.legend(handles=legend_elements, loc='upper right')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Visualization saved to: {output_path}")
        
    except ImportError:
        logger.warning("Matplotlib not available. Skipping visualization.")
    except Exception as e:
        logger.error(f"Failed to create visualization: {e}")
