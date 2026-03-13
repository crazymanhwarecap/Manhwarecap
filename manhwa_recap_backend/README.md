# Manhwa Recap Studio Backend

Production-ready FastAPI backend for generating YouTube recap videos from manhwa chapter images.

## Features
- Project creation from chapter ZIP uploads
- AI scene breakdown generation via OpenAI
- Scene editing via REST API
- Narration voice generation via ElevenLabs
- Async scene rendering (MoviePy + FFmpeg)
- Final export that concatenates all rendered scenes
- JSON timeline workflow with modular services

## Project Structure

```text
manhwa_recap_backend/
  app/
    main.py
    core/
      config.py
    models/
      project.py
      scene.py
      timeline.py
    services/
      chapter_processor.py
      scene_generator.py
      voice_generator.py
      subtitle_generator.py
      video_renderer.py
      export_service.py
    api/
      project_routes.py
      scene_routes.py
      render_routes.py
    utils/
      file_manager.py
      ffmpeg_helper.py
      timeline_manager.py
      logger.py
  projects/
  requirements.txt
  README.md
```

## Setup

1. Install dependencies

```bash
pip install -r requirements.txt
```

2. Create `.env` in `manhwa_recap_backend/`:

```env
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4o-mini
ELEVENLABS_API_KEY=your_elevenlabs_key
ELEVENLABS_VOICE_ID=EXAVITQu4vr4xnSDxMaL
```

3. Run server

```bash
uvicorn app.main:app --reload
```

## API Endpoints
- `POST /create_project` (multipart: `title`, `chapter_zip`)
- `POST /generate_scenes/{project_id}`
- `PUT /update_scene/{project_id}/{scene_id}`
- `POST /generate_voice/{project_id}/{scene_id}`
- `POST /render_scene/{project_id}/{scene_id}`
- `POST /export_video/{project_id}`
- `GET /health`

## Timeline JSON Format

`projects/{project_id}/timeline.json`

```json
[
  {
    "scene_id": 1,
    "title": "The Betrayal",
    "narration": "In a world ruled by demons...",
    "audio_file": "scene_1.mp3",
    "panels": [
      {"image": "panel1.jpg", "start": 0, "end": 20},
      {"image": "panel2.jpg", "start": 20, "end": 40}
    ]
  }
]
```
