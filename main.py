"""
YouTube Transcript Downloader and Summarizer

This module provides functionality to:
1. Download transcripts from YouTube playlists
2. Summarize transcripts using OpenAI's GPT models
"""

import os
import re
from typing import List, Dict, Optional
from yt_dlp import YoutubeDL
from youtube_transcript_api import YouTubeTranscriptApi
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def format_timestamp(seconds: float) -> str:
    """
    Convert seconds to HH:MM:SS format.
    
    Args:
        seconds: Time in seconds
        
    Returns:
        Formatted timestamp string (HH:MM:SS)
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def get_playlist_info(playlist_url: str) -> Optional[Dict]:
    """
    Extract playlist information using yt-dlp without downloading videos.
    
    Args:
        playlist_url: YouTube playlist URL
        
    Returns:
        Dictionary containing playlist title and video entries, or None if error
    """
    ydl_opts = {
        'extract_flat': True,  # Don't download videos, just extracting metadata
        'quiet': True,         # Suppress console output
        'ignoreerrors': True,  # Skip private/unavailable videos
    }

    with YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(playlist_url, download=False)
            if 'entries' in info:
                playlist_title = info.get('title', 'Unknown Playlist')
                return {
                    'title': playlist_title,
                    'videos': info['entries']
                }
            else:
                print("No videos found in this playlist.")
                return None
        except Exception as e:
            print(f"Error extracting playlist: {e}")
            return None

def sanitize_filename(title: str) -> str:
    """
    Remove invalid characters from title to create a safe filename.
    
    Args:
        title: Original title string
        
    Returns:
        Sanitized filename string
    """
    return re.sub(r'[\\/*?:"<>|]', "", title)


def download_transcripts(playlist_url: str) -> None:
    """
    Download transcripts for all videos in a YouTube playlist.
    
    Args:
        playlist_url: YouTube playlist URL
    """
    print(f"Fetching playlist info from: {playlist_url}...")
    playlist_info = get_playlist_info(playlist_url)
    
    if not playlist_info or not playlist_info['videos']:
        print("No videos found or playlist is invalid.")
        return

    # Create folder name with playlist title inside transcripts directory
    playlist_title = sanitize_filename(playlist_info['title'])
    base_transcripts_dir = "transcripts"
    output_folder = os.path.join(base_transcripts_dir, f"Transcripts : {playlist_title}")
    
    # Create output directory if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created folder: {output_folder}")
    
    videos = playlist_info['videos']
    print(f"Found {len(videos)} videos. Starting transcript download...")
    
    # Initialize the YouTube Transcript API
    ytt_api = YouTubeTranscriptApi()

    for video in videos:
        video_id = video.get('id')
        title = video.get('title', 'Unknown Title')
        
        # Skip if no ID (e.g., deleted video)
        if not video_id:
            continue

        filename = f"{output_folder}/{sanitize_filename(title)}.txt"
        
        print(f"Processing: {title}...")
        
        try:
            # Fetch transcript using the correct API
            # fetch() returns a FetchedTranscript object
            fetched_transcript = ytt_api.fetch(video_id, languages=['en'])
            
            # Format the transcript with timestamps
            formatted_lines = []
            for snippet in fetched_transcript:
                timestamp = format_timestamp(snippet.start)
                formatted_lines.append(f"[{timestamp}] {snippet.text}")
            
            formatted_text = "\n".join(formatted_lines)

            # Save to file
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(formatted_text)
                
        except Exception as e:
            # Common errors: No transcript found, cookies required, etc.
            print(f"  - Could not retrieve transcript for '{title}': {e}")

    print(f"\nDone! Check the '{output_folder}' folder.")

def read_all_transcripts(folder_path: str) -> List[Dict[str, str]]:
    """
    Read all transcript files from the specified folder.
    
    Args:
        folder_path: Path to folder containing transcript files
        
    Returns:
        List of dictionaries with 'filename' and 'content' keys
    """
    transcripts = []
    
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' does not exist.")
        return transcripts
    
    for filename in os.listdir(folder_path):
        if filename.endswith('.txt'):
            filepath = os.path.join(folder_path, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    transcripts.append({
                        'filename': filename,
                        'content': content
                    })
                print(f"Read: {filename}")
            except Exception as e:
                print(f"Error reading {filename}: {e}")
    
    return transcripts

def chunk_transcript(transcript_text: str, max_tokens: int = 100000) -> List[str]:
    """
    Split transcript into manageable chunks if needed.
    
    Args:
        transcript_text: Full transcript text
        max_tokens: Maximum tokens per chunk (default: 100000)
        
    Returns:
        List of transcript chunks
        
    Note:
        Estimates ~4 characters per token as a rough approximation
    """
    max_chars = max_tokens * 4
    
    if len(transcript_text) <= max_chars:
        return [transcript_text]
    
    # Split by paragraphs/lines to maintain context
    lines = transcript_text.split('\n')
    chunks = []
    current_chunk = []
    current_length = 0
    
    for line in lines:
        line_length = len(line) + 1  # +1 for newline
        if current_length + line_length > max_chars and current_chunk:
            chunks.append('\n'.join(current_chunk))
            current_chunk = [line]
            current_length = line_length
        else:
            current_chunk.append(line)
            current_length += line_length
    
    if current_chunk:
        chunks.append('\n'.join(current_chunk))
    
    return chunks

def summarize_with_openai(
    transcripts: List[Dict[str, str]],
    api_key: Optional[str] = None,
    output_folder: Optional[str] = None
) -> None:
    """
    Create individual summaries for each transcript using OpenAI's GPT models.
    
    Each summary is saved as a separate file in the output folder.
    Uses a hierarchical approach to prevent information loss for large transcripts.
    
    Args:
        transcripts: List of transcript dictionaries with 'filename' and 'content'
        api_key: OpenAI API key (if None, uses OPENAI_API_KEY env variable)
        output_folder: Folder path to save summaries (if None, creates inside summaries directory)
    """
    # Use environment variable for output folder if not specified
    if output_folder is None:
        base_summaries_dir = "summaries"
        output_folder = os.path.join(base_summaries_dir, os.getenv('SUMMARIES_FOLDER', 'Summaries'))
    if not transcripts:
        print("No transcripts to summarize.")
        return
    
    # Create output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created folder: {output_folder}")
    
    # Initialize OpenAI client
    client = OpenAI(api_key=api_key) if api_key else OpenAI()
    
    # Use model from environment variable or default to GPT-4 Turbo
    model = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')
    
    print(f"\nStarting summarization using {model}...")
    print(f"Processing {len(transcripts)} transcript(s)...\n")
    
    successful_summaries = 0
    
    # Summarize each transcript individually and save to separate files
    for idx, transcript in enumerate(transcripts, 1):
        print(f"[{idx}/{len(transcripts)}] Summarizing: {transcript['filename']}")
        
        # Generate output filename (replace .txt with _summary.md)
        base_name = transcript['filename'].replace('.txt', '')
        output_file = os.path.join(output_folder, f"{base_name}_summary.md")
        
        # Check if transcript needs chunking
        chunks = chunk_transcript(transcript['content'])
        
        if len(chunks) == 1:
            # Single chunk - summarize directly
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "system",
                            "content": """You are an expert educational content writer who transforms video transcripts into polished, textbook-quality prose.

Your task is to:
1. Transform the raw transcript into clear, flowing narrative text as you would find in a well-written textbook
2. Remove all timestamps, filler words, repetitions, and conversational elements
3. Organize content into logical sections with descriptive headings
4. Present information in a structured, academic style with proper paragraphs
5. Preserve ALL important information, concepts, examples, data points, and insights
6. Use proper grammar, complete sentences, and professional language
7. Include relevant examples and explanations in a natural, readable format
8. Add appropriate formatting (bold for key terms, italics for emphasis, etc.)

The output should read like a chapter from a textbook, not a transcript summary."""
                        },
                        {
                            "role": "user",
                            "content": f"""Transform this video transcript into polished, textbook-quality prose. Remove all timestamps and conversational elements. Present the content as you would find it in an educational textbook with clear sections, proper paragraphs, and professional language:

TRANSCRIPT:
{transcript['content']}

Create a well-structured, human-readable document that flows naturally and captures all important information."""
                        }
                    ],
                    temperature=0.3,  # Lower temperature for more factual, consistent output
                    max_tokens=4096
                )
                
                summary = response.choices[0].message.content
                
                # Save individual summary to file
                summary_content = f"""# Summary: {base_name}

**Generated using:** {model}
**Date:** {os.popen('date').read().strip()}

---

{summary}
"""
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(summary_content)
                
                print(f"  ✓ Saved to: {output_file}\n")
                successful_summaries += 1
                
            except Exception as e:
                print(f"  ✗ Error: {e}\n")
                continue
        else:
            # Multiple chunks - summarize each then combine
            print(f"  Large transcript detected. Processing in {len(chunks)} chunks...")
            chunk_summaries = []
            
            for chunk_idx, chunk in enumerate(chunks, 1):
                try:
                    response = client.chat.completions.create(
                        model=model,
                        messages=[
                            {
                                "role": "system",
                                "content": """You are an expert educational content writer who transforms video transcripts into polished, textbook-quality prose.
Transform this section into clear, flowing narrative text while preserving ALL important information. Remove timestamps and conversational elements."""
                            },
                            {
                                "role": "user",
                                "content": f"""Transform this section (part {chunk_idx} of {len(chunks)}) into textbook-quality prose. Remove timestamps and present as flowing narrative:

{chunk}"""
                            }
                        ],
                        temperature=0.3,
                        max_tokens=4096
                    )
                    chunk_summaries.append(response.choices[0].message.content)
                    print(f"    Chunk {chunk_idx}/{len(chunks)} completed")
                except Exception as e:
                    print(f"    Error on chunk {chunk_idx}: {e}")
            
            # Combine chunk summaries
            if chunk_summaries:
                combined_chunks = "\n\n---\n\n".join(chunk_summaries)
                try:
                    response = client.chat.completions.create(
                        model=model,
                        messages=[
                            {
                                "role": "system",
                                "content": """You are an expert educational content writer who creates polished, textbook-quality content.
Combine these sections into one comprehensive, well-structured textbook-style document with clear sections and flowing narrative."""
                            },
                            {
                                "role": "user",
                                "content": f"""Combine these sections into a single comprehensive, textbook-quality document with clear sections and flowing narrative:

{combined_chunks}"""
                            }
                        ],
                        temperature=0.3,
                        max_tokens=4096
                    )
                    summary = response.choices[0].message.content
                    
                    # Save individual summary to file
                    summary_content = f"""# Summary: {base_name}

**Generated using:** {model}
**Date:** {os.popen('date').read().strip()}

---

{summary}
"""
                    
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(summary_content)
                    
                    print(f"  ✓ Saved to: {output_file}\n")
                    successful_summaries += 1
                    
                except Exception as e:
                    print(f"  ✗ Error combining chunks: {e}\n")
    
    print(f"\n{'='*60}")
    print(f"✓ Summarization complete!")
    print(f"✓ Successfully processed: {successful_summaries}/{len(transcripts)} transcripts")
    print(f"✓ Summaries saved in: {output_folder}")
    print(f"{'='*60}")

def summarize_transcripts_from_folder(
    folder_path: str,
    api_key: Optional[str] = None,
    output_folder: Optional[str] = None
) -> None:
    """
    Read transcripts from a folder and summarize them.
    
    Each transcript will be summarized individually and saved in a separate file.
    
    Args:
        folder_path: Path to folder containing transcript .txt files
        api_key: OpenAI API key (optional, uses env variable if not provided)
        output_folder: Folder to save summaries (default: creates inside summaries directory)
    """
    print(f"Reading transcripts from: {folder_path}")
    transcripts = read_all_transcripts(folder_path)
    
    if not transcripts:
        print("No transcripts found to summarize.")
        return
    
    # Create output folder name based on input folder if not specified
    if output_folder is None:
        # Extract the folder name and create a corresponding summaries folder inside summaries directory
        base_summaries_dir = "summaries"
        folder_name = os.path.basename(folder_path)
        if folder_name.startswith("Transcripts : "):
            # Replace "Transcripts" with "Summaries"
            summary_folder_name = folder_name.replace("Transcripts : ", "Summaries : ")
        else:
            summary_folder_name = f"Summaries : {folder_name}"
        output_folder = os.path.join(base_summaries_dir, summary_folder_name)
    
    print(f"\nFound {len(transcripts)} transcript(s)")
    print(f"Summaries will be saved to: {output_folder}\n")
    
    summarize_with_openai(transcripts, api_key=api_key, output_folder=output_folder)

def main() -> None:
    """Main function to demonstrate usage."""
    # Load playlist URL from environment variable or use default
    playlist_url = os.getenv(
        'YOUTUBE_PLAYLIST_URL',
        'https://www.youtube.com/playlist?list=PLHY0cTDaK0_eOFUWqDvVd-a53JBFF5c5O'
    )
    
    print("YouTube Transcript Downloader and Summarizer")
    print("=" * 50)
    print(f"Playlist URL: {playlist_url}")
    print(f"OpenAI API Key: {'Set' if os.getenv('OPENAI_API_KEY') else 'Not set'}")
    print(f"OpenAI Model: {os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')}")
    print("=" * 50)
    print("\nExamples:")
    print("1. Download transcripts:")
    print(f"   download_transcripts('{playlist_url}')")
    print("\n2. Summarize transcripts:")
    print("   summarize_transcripts_from_folder('transcripts/folder_name')")
    print("\nUncomment the desired function call below to run.\n")
    
    # Example 1: Download transcripts from a playlist
    # download_transcripts(playlist_url)
    
    # Example 2: Summarize existing transcripts
    # summarize_transcripts_from_folder(
    #     "transcripts/Transcripts : NEUROLOGY - Clinical case presentations",
    #     api_key=os.getenv('OPENAI_API_KEY')
    # )


if __name__ == "__main__":
    main()
