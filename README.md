# YouTube Transcript Summary Tool

A Python tool to download YouTube playlist transcripts and generate AI-powered summaries using OpenAI's GPT-4.

## Features

- 📥 Download transcripts from YouTube playlists
- 🤖 AI-powered summarization using GPT-4 Turbo
- 📝 Individual summaries for each video
- 🔧 Environment variable configuration via .env file
- 📊 Hierarchical summarization for long transcripts
- 🎯 Low hallucination rate with factual output

## Installation

1. **Clone the repository** (or download the files)

2. **Install dependencies using uv**:
```bash
uv sync
```

3. **Set up environment variables**:
```bash
# Copy the example .env file
cp .env.example .env

# Edit .env and add your configuration
```

## Configuration

Create a `.env` file in the project root with the following variables:

```env
# Required: OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here

# Optional: YouTube Playlist URL
YOUTUBE_PLAYLIST_URL=https://www.youtube.com/playlist?list=YOUR_PLAYLIST_ID_HERE

# Optional: OpenAI Model (default: gpt-4-turbo-preview)
OPENAI_MODEL=gpt-4-turbo-preview

# Optional: Output Folders
TRANSCRIPTS_FOLDER=Transcripts
SUMMARIES_FOLDER=Summaries
```

### Getting an OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy it to your `.env` file

## Quick Start

```python
from main import download_transcripts, summarize_transcripts_from_folder

# 1. Download transcripts from a playlist
PLAYLIST_URL = "https://www.youtube.com/playlist?list=YOUR_PLAYLIST_ID"
download_transcripts(PLAYLIST_URL)

# 2. Summarize the downloaded transcripts
summarize_transcripts_from_folder("Transcripts : Your Playlist Name")
```

## Usage

See [USAGE.md](USAGE.md) for detailed usage instructions.

## Project Structure

```
youtube-transcript-summary/
├── .env                    # Your configuration (not in git)
├── .env.example           # Example configuration template
├── .gitignore             # Git ignore rules
├── main.py                # Main application code
├── pyproject.toml         # Project dependencies
├── README.md              # This file
├── USAGE.md               # Detailed usage guide
├── Transcripts : [Name]/  # Downloaded transcripts
└── Summaries : [Name]/    # Generated summaries
```

## Cost Considerations

- GPT-4 Turbo pricing: ~$0.01 per 1K input tokens, ~$0.03 per 1K output tokens
- A typical 1-hour transcript (~10K words) costs approximately $0.50-$2.00 to summarize
- Monitor your usage on the [OpenAI Platform](https://platform.openai.com/usage)

## Security Notes

- ⚠️ Never commit your `.env` file to version control
- ⚠️ Keep your OpenAI API key secure
- ✅ The `.gitignore` file is configured to exclude `.env`
- ✅ Use `.env.example` as a template for others

## Troubleshooting

**Import errors after installation:**
```bash
uv sync
```

**OpenAI API key not found:**
- Ensure `.env` file exists in project root
- Check that `OPENAI_API_KEY` is set correctly
- No quotes needed around the key value

**Rate limit errors:**
- Wait a few seconds between API calls
- Consider upgrading to a paid OpenAI account

## License

MIT License - feel free to use and modify as needed.