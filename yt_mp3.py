import subprocess
import os
import sys
from pathlib import Path

def get_downloads_folder():
    """Automatically detect the user's Downloads folder"""
    # Try to get the user's Downloads folder
    try:
        # Windows/Mac/Linux compatible
        downloads_path = str(Path.home() / "Downloads")
        if os.path.exists(downloads_path):
            return downloads_path
    except:
        pass
    
    # Fallback options
    possible_paths = [
        "Downloads",  # Capital D
        "downloads",  # Lowercase d  
        "Download",   # Singular
        os.path.expanduser("~/Downloads"),
        os.path.expanduser("~/downloads"),
        "."  # Current directory as last resort
    ]
    
    for path in possible_paths:
        if os.path.exists(path) or path == ".":
            return path
    
    return "Downloads"  # Default

def download_audio(url, custom_path=None):
    """Download audio with smart folder detection"""
    try:
        # Use custom path or auto-detect Downloads folder
        if custom_path:
            output_dir = custom_path
        else:
            output_dir = get_downloads_folder()
        
        # Create directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"📁 Created directory: {output_dir}")
        
        print(f"📥 Downloading to: {output_dir}")
        
        # Download best audio format
        cmd = [
            'yt-dlp',
            '--format', 'bestaudio',
            '--output', os.path.join(output_dir, '%(title)s.%(ext)s'),
            '--no-playlist',
            '--ignore-errors',
            '--no-warnings',
            url
        ]
        
        result = subprocess.run(cmd, text=True)
        
        if result.returncode == 0:
            print("✅ Download completed!")
            print(f"📁 Check folder: {os.path.abspath(output_dir)}")
            return True
        else:
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def download_mp3_if_possible(url, custom_path=None):
    """Try MP3 conversion, fallback to audio download"""
    try:
        if custom_path:
            output_dir = custom_path
        else:
            output_dir = get_downloads_folder()
            
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        print(f"📥 Trying MP3 conversion to: {output_dir}")
        
        # Try MP3 conversion first
        cmd = [
            'yt-dlp',
            '--extract-audio',
            '--audio-format', 'mp3',
            '--audio-quality', '192K',
            '--output', os.path.join(output_dir, '%(title)s.%(ext)s'),
            '--no-playlist',
            '--ignore-errors',
            url
        ]
        
        result = subprocess.run(cmd, text=True, capture_output=True)
        
        if result.returncode == 0:
            print("✅ MP3 conversion successful!")
            print(f"📁 File saved in: {os.path.abspath(output_dir)}")
            return True
        elif "ffmpeg" in result.stderr.lower() or "ffprobe" in result.stderr.lower():
            print("⚠️ FFmpeg not found - downloading audio file instead...")
            return download_audio(url, custom_path)
        else:
            print("❌ MP3 conversion failed, trying audio download...")
            return download_audio(url, custom_path)
            
    except Exception as e:
        print(f"❌ Conversion error: {e}")
        return download_audio(url, custom_path)

def main():
    print("🎶 Smart YouTube Audio Downloader")
    print("=" * 45)
    
    # Show detected Downloads folder
    detected_folder = get_downloads_folder()
    print(f"📁 Detected Downloads folder: {os.path.abspath(detected_folder)}")
    
    print("\nOptions:")
    print("1. Download to detected Downloads folder")
    print("2. Choose custom folder")
    
    choice = input("\nSelect option (1 or 2): ").strip()
    
    custom_path = None
    if choice == '2':
        custom_path = input("Enter folder path (or press Enter for current directory): ").strip()
        if not custom_path:
            custom_path = "."
    
    print()
    
    while True:
        try:
            url = input("Enter YouTube URL (or 'quit' to exit): ").strip()
            
            if url.lower() in ['quit', 'q', 'exit']:
                print("👋 Goodbye!")
                break
                
            if not url:
                print("❌ Please enter a valid URL")
                continue
                
            if not any(domain in url for domain in ["youtube.com", "youtu.be"]):
                print("❌ Please enter a valid YouTube URL")
                continue
            
            print("\n" + "="*50)
            
            # Try MP3 first, fallback to regular audio
            success = download_mp3_if_possible(url, custom_path)
            
            if success:
                print("🎵 Download successful!")
                
                # List downloaded files
                target_dir = custom_path if custom_path else detected_folder
                try:
                    files = [f for f in os.listdir(target_dir) if f.lower().endswith(('.mp3', '.webm', '.m4a', '.opus'))]
                    if files:
                        print("📂 Recent audio files:")
                        for file in files[-3:]:  # Show last 3 files
                            print(f"   • {file}")
                except:
                    pass
                    
            else:
                print("❌ Download failed.")
            
            print("="*50)
            
            another = input("\nDownload another? (y/n): ").strip().lower()
            if another not in ['y', 'yes']:
                break
                    
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()