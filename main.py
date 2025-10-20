from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound, VideoUnavailable

app = FastAPI(title="YouTube Transcript Service")

# Optional: allow any origin (helpful if you ever call from browser; safe for this demo)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/transcript")
def get_transcript(videoId: str, lang: str = "en"):
    """
    Example: /transcript?videoId=6o02uGWuMD0&lang=en
    Returns: { "videoId": "...", "transcript": [ {text,start,duration}, ... ] }
    """
    try:
        # Try the requested language first, then fall back to auto-generated English, then any available
        preferred_langs = [lang, "en", "en-US", "en-GB"]
        transcript = YouTubeTranscriptApi.get_transcript(videoId, languages=preferred_langs)
        return {"videoId": videoId, "transcript": transcript}
    except TranscriptsDisabled:
        raise HTTPException(status_code=404, detail="Transcripts are disabled for this video.")
    except NoTranscriptFound:
        raise HTTPException(status_code=404, detail="No transcript found for this video.")
    except VideoUnavailable:
        raise HTTPException(status_code=404, detail="Video unavailable or ID invalid.")
    except Exception as e:
        # Generic catch-all (network, rate-limits, etc.)
        raise HTTPException(status_code=500, detail=str(e))
