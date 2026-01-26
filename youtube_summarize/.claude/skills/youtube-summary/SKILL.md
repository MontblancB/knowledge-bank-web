---
name: youtube-summary
description: Automatically summarize YouTube videos and save as Markdown. Use when the user provides a YouTube URL or asks to summarize a YouTube video.
argument-hint: <YouTube_URL> [optional-vault-path]
---

YouTube 영상을 자동으로 요약하고 Markdown으로 저장하는 스킬입니다.

## Usage

```
/youtube-summary <YouTube_URL> [Obsidian_Vault_Path]
```

## Arguments

- `YouTube_URL` (필수): YouTube 영상 URL
- `Obsidian_Vault_Path` (선택): Obsidian Vault 경로

## Examples

```
/youtube-summary https://www.youtube.com/watch?v=dQw4w9WgXcQ
/youtube-summary https://youtu.be/abc123 ~/Documents/Obsidian
```

## Instructions

When the user invokes this skill:

1. Extract the YouTube URL from the arguments
2. Extract the optional Obsidian vault path (if provided)
3. Run the YouTube summarizer script using the `yts` command in the project root
4. The script will:
   - Download YouTube transcript (Korean → English → Auto-generated)
   - Generate AI summary using Google Gemini
   - Save to `Youtube/YYYYMMDD_제목.md`
   - Copy to Obsidian vault if path provided
5. Show the user the generated markdown file path

Execute the following command:

```bash
cd /Users/se-hyunbaek/Desktop/WorkSpace/77_KnowledgeBank/youtube_summarize && ./yts $ARGUMENTS
```

## Requirements

- Python 3.7+
- Required packages: youtube-transcript-api, google-generativeai, yt-dlp
- GOOGLE_API_KEY environment variable must be set in .env file

## Output

Creates a markdown file in `Youtube/` directory with:
- Video title and metadata
- Structured summary in Korean
- Source link and timestamp
