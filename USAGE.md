# YouTube Transcript Summary Tool - Usage Guide

## Features

1. **Download Transcripts**: Download transcripts from YouTube playlists
2. **AI-Powered Summarization**: Create comprehensive summaries using OpenAI's GPT-4 Turbo

## Installation

1. Install dependencies:
```bash
uv sync
```

2. Set up your configuration using a `.env` file:
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your configuration
```

Your `.env` file should contain:
```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional
YOUTUBE_PLAYLIST_URL=https://www.youtube.com/playlist?list=YOUR_PLAYLIST_ID
OPENAI_MODEL=gpt-4-turbo-preview
SUMMARIES_FOLDER=Summaries
```

**Alternative**: You can still use environment variables directly:
```bash
export OPENAI_API_KEY='your-api-key-here'
```

## Usage

### 1. Download Transcripts from a Playlist

**Option A: Using .env file** (Recommended)

Set `YOUTUBE_PLAYLIST_URL` in your `.env` file, then:

```python
from main import download_transcripts
import os

PLAYLIST_URL = os.getenv('YOUTUBE_PLAYLIST_URL')
download_transcripts(PLAYLIST_URL)
```

**Option B: Direct URL**

```python
from main import download_transcripts

PLAYLIST_URL = "https://www.youtube.com/playlist?list=YOUR_PLAYLIST_ID"
download_transcripts(PLAYLIST_URL)
```

This will create a folder named `Transcripts : [Playlist Name]` with all transcript files.

### 2. Summarize Transcripts

**Option A: Using .env file** (Recommended)

With `OPENAI_API_KEY` set in your `.env` file:

```python
from main import summarize_transcripts_from_folder

# API key is automatically loaded from .env
# Output folder defaults to "Summaries : [folder name]"
summarize_transcripts_from_folder(
    folder_path="Transcripts : Memory Series - Dr.S R Chandra"
)
```

**Option B: Custom configuration**

Override defaults or specify custom values:

```python
summarize_transcripts_from_folder(
    folder_path="Transcripts : Memory Series - Dr.S R Chandra",
    api_key="your-api-key-here",  # Override .env
    output_folder="My Custom Summaries"  # Custom output folder
)
```

This will create a folder with individual summary files for each transcript.

## How the Summarization Works

The summarization creates **individual summary files** for each transcript to prevent information loss:

1. **Individual Summaries**: Each transcript is summarized separately and saved as its own file
   - For large transcripts, they are split into chunks, each summarized, then combined
   - Uses GPT-4 Turbo with low temperature (0.3) for factual accuracy
   - Each summary is saved as `[transcript_name]_summary.md`

2. **Output Organization**: Summaries are organized in a playlist-specific folder
   - Folder naming: `Summaries : [Playlist Name]`
   - Mirrors the structure of the transcript folders
   - Each file contains metadata (model used, date) and the detailed summary

3. **Output Format**: Each summary markdown file includes:
   - Title with transcript name
   - Metadata (model used, date)
   - Comprehensive summary with clear structure and bullet points

## Key Features to Prevent Hallucinations

- **Low Temperature (0.3)**: Ensures factual, consistent output
- **Hierarchical Summarization**: Prevents information loss in long transcripts
- **Explicit Instructions**: System prompts emphasize preserving ALL important information
- **GPT-4 Turbo**: Uses OpenAI's most capable model for accuracy
- **Chunking Strategy**: Large transcripts are split intelligently to maintain context

## Example

```python
# In main.py, uncomment these lines:
if __name__ == "__main__":
    # Download transcripts
    PLAYLIST_URL = "https://www.youtube.com/playlist?list=PLHY0cTDaK0_e7j70__Kfh5ow1wezfVN0b"
    download_transcripts(PLAYLIST_URL)
    
    # Summarize them (creates "Summaries : Memory Series - Dr.S R Chandra" folder)
    summarize_transcripts_from_folder(
        "Transcripts : Memory Series - Dr.S R Chandra"
    )
```

This will create:
- `Summaries : Memory Series - Dr.S R Chandra/Part 1 - Neural Basis of Memory_summary.md`
- `Summaries : Memory Series - Dr.S R Chandra/Part 2 - Approach To Dementia_summary.md`
- `Summaries : Memory Series - Dr.S R Chandra/Part 3 Dementia - Various subtypes and illustrative cases_summary.md`
- `Summaries : Memory Series - Dr.S R Chandra/Introduction to Aging (Nervous System)  Prof. S R Chandra_summary.md`

## Cost Considerations

- GPT-4 Turbo pricing: ~$0.01 per 1K input tokens, ~$0.03 per 1K output tokens
- A typical 1-hour transcript (~10K words) costs approximately $0.50-$2.00 to summarize
- The hierarchical approach may use more tokens but ensures no information loss

## Environment Variables Reference

All configuration can be managed via the `.env` file:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | Yes | - | Your OpenAI API key |
| `YOUTUBE_PLAYLIST_URL` | No | - | Default playlist URL to process |
| `OPENAI_MODEL` | No | `gpt-4-turbo-preview` | OpenAI model to use |
| `SUMMARIES_FOLDER` | No | `Summaries` | Default folder for summaries |

## Troubleshooting

**Error: "Import 'openai' could not be resolved"**
- Run `uv sync` to install dependencies

**Error: "OpenAI API key not found"**
- Create a `.env` file with `OPENAI_API_KEY=your-key`
- Or set environment variable: `export OPENAI_API_KEY='your-key'`
- Or pass it directly to the function

**Error: "Import 'dotenv' could not be resolved"**
- Run `uv sync` to install python-dotenv

**Error: "Rate limit exceeded"**
- Wait a few seconds between API calls
- Consider using a paid OpenAI account for higher rate limits

**.env file not being read**
- Ensure `.env` is in the project root directory
- Check file permissions (should be readable)
- Verify no syntax errors in `.env` (no quotes needed for values)