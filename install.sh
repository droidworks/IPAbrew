#!/bin/bash

# Audio to IPA Converter - Installation Script
# This script installs all necessary dependencies for the Audio to IPA converter

set -e  # Exit on any error

echo "🎵 Audio to IPA Converter - Installation Script"
echo "=============================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python $REQUIRED_VERSION or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python $PYTHON_VERSION found"

# Detect operating system
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
    OS="windows"
else
    OS="unknown"
fi

echo "🖥️  Detected OS: $OS"

# Install system dependencies
echo ""
echo "📦 Installing system dependencies..."

if [ "$OS" == "macos" ]; then
    # Check if Homebrew is installed
    if ! command -v brew &> /dev/null; then
        echo "❌ Homebrew is not installed. Please install Homebrew first:"
        echo "   /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
        exit 1
    fi
    
    echo "Installing FFmpeg..."
    brew install ffmpeg
    
    echo "Installing espeak-ng..."
    brew install espeak-ng
    
elif [ "$OS" == "linux" ]; then
    # Detect package manager
    if command -v apt-get &> /dev/null; then
        echo "Using apt-get..."
        sudo apt-get update
        sudo apt-get install -y ffmpeg espeak-ng
    elif command -v yum &> /dev/null; then
        echo "Using yum..."
        sudo yum install -y ffmpeg espeak-ng
    elif command -v dnf &> /dev/null; then
        echo "Using dnf..."
        sudo dnf install -y ffmpeg espeak-ng
    elif command -v pacman &> /dev/null; then
        echo "Using pacman..."
        sudo pacman -S ffmpeg espeak-ng
    else
        echo "⚠️  Could not detect package manager. Please install FFmpeg and espeak-ng manually."
    fi
    
elif [ "$OS" == "windows" ]; then
    echo "⚠️  Windows detected. Please install the following manually:"
    echo "   1. FFmpeg: https://ffmpeg.org/download.html"
    echo "   2. espeak-ng: https://github.com/espeak-ng/espeak-ng/releases"
    echo "   3. Add both to your system PATH"
    echo ""
    echo "Press Enter when you have installed the dependencies..."
    read
fi

# Install Python dependencies
echo ""
echo "🐍 Installing Python dependencies..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "Installing Python packages..."
pip install -r requirements.txt

# Test installation
echo ""
echo "🧪 Testing installation..."

# Run basic tests
if python3 test_audio_to_ipa.py; then
    echo "✅ Installation test passed!"
else
    echo "⚠️  Installation test failed, but the basic setup should work."
    echo "   You may need to install additional dependencies or check your system setup."
fi

# Create example script
echo ""
echo "📝 Creating example script..."

cat > run_example.py << 'EOF'
#!/usr/bin/env python3
"""
Quick example script for Audio to IPA Converter.
"""

from audio_to_ipa import AudioToIPAConverter
import os

def main():
    print("🎵 Audio to IPA Converter - Quick Example")
    print("=" * 40)
    
    # Check for audio files
    audio_files = []
    for ext in ['.wav', '.mp3', '.m4a', '.flac']:
        audio_files.extend([f for f in os.listdir('.') if f.endswith(ext)])
    
    if not audio_files:
        print("❌ No audio files found in current directory.")
        print("   Please add some audio files (.wav, .mp3, .m4a, .flac) to test the converter.")
        return
    
    print(f"📁 Found {len(audio_files)} audio file(s):")
    for file in audio_files:
        print(f"   - {file}")
    
    # Initialize converter
    print("\n🔄 Initializing converter...")
    converter = AudioToIPAConverter(language="en-us")
    
    # Process first audio file
    audio_file = audio_files[0]
    print(f"\n🎵 Processing: {audio_file}")
    
    try:
        results = converter.convert_audio_to_ipa(audio_file)
        
        print(f"\n📊 Results ({len(results)} segments):")
        for i, result in enumerate(results):
            print(f"\n--- Segment {i+1} ---")
            print(f"Speaker: {result['speaker']}")
            print(f"Time: {result['start_time']:.2f}s - {result['end_time']:.2f}s")
            print(f"Text: {result['text']}")
            print(f"IPA: {result['ipa_phonemes']}")
        
        # Save results
        output_file = f"{os.path.splitext(audio_file)[0]}_ipa_results.txt"
        converter.save_results(results, output_file)
        print(f"\n💾 Results saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error processing audio: {e}")
        print("   Make sure you have installed all dependencies correctly.")

if __name__ == "__main__":
    main()
EOF

chmod +x run_example.py

echo ""
echo "🎉 Installation completed!"
echo ""
echo "📚 Next steps:"
echo "   1. Add some audio files to this directory"
echo "   2. Run: python run_example.py"
echo "   3. Or use: python audio_to_ipa.py your_audio_file.wav"
echo ""
echo "📖 For more information, see README.md"
echo ""
echo "🔧 Troubleshooting:"
echo "   - If you get 'espeak-ng not found', make sure it's installed and in your PATH"
echo "   - If you get 'FFmpeg not found', make sure it's installed and in your PATH"
echo "   - For speaker diarization, set HUGGINGFACE_TOKEN environment variable"
echo ""
echo "Happy phonetic analysis! 🎵🔤"
