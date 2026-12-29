import json
import os
import tempfile
import traceback

from tts_generator import generate_voiceover
from video_renderer import concat_clips, create_scene_card, render_scene_clip
from webhook_client import send_webhook


def _parse_script_json(raw_value: str) -> dict:
    if not raw_value:
        return {}
    data = json.loads(raw_value)
    if isinstance(data, str) and data.strip():
        data = json.loads(data)
    return data if isinstance(data, dict) else {}


def main() -> None:
    project_id = os.getenv("PROJECT_ID", "").strip()
    raw_script = os.getenv("SCRIPT_JSON", "").strip()
    gdrive_folder_id = os.getenv("GDRIVE_FOLDER_ID", "").strip()

    if not project_id:
        raise RuntimeError("PROJECT_ID wajib ada.")

    try:
        script_json = _parse_script_json(raw_script)
        scenes = script_json.get("scenes") or []
        if not scenes:
            scenes = [
                {
                    "scene_index": 1,
                    "voiceover_text": script_json.get("cta_text") or "Draft video AutoStream siap.",
                    "visual_cue": "AutoStream Preview",
                }
            ]

        clips = []
        with tempfile.TemporaryDirectory() as tmpdir:
            for idx, scene in enumerate(scenes, start=1):
                voice_text = scene.get("voiceover_text") or scene.get("visual_cue") or f"Scene {idx}"
                cue_text = scene.get("visual_cue") or voice_text

                audio_path = os.path.join(tmpdir, f"scene_{idx}.mp3")
                card_path = os.path.join(tmpdir, f"scene_{idx}.png")
                clip_path = os.path.join(tmpdir, f"scene_{idx}.mp4")

                generate_voiceover(voice_text, audio_path)
                create_scene_card(cue_text, card_path)
                render_scene_clip(card_path, audio_path, clip_path)
                clips.append(clip_path)

            final_video_path = os.path.join(tmpdir, f"{project_id}_final.mp4")
            concat_clips(clips, final_video_path)
            video_size = os.path.getsize(final_video_path)

        send_webhook({
            "project_id": project_id,
            "step": "EDITING",
            "status": "SUCCESS",
            "payload": {
                "gdrive_folder_id": gdrive_folder_id,
                "scene_count": len(clips),
                "video_size_bytes": video_size,
                "video_ready": True,
            },
        })
    except Exception as exc:
        err_msg = f"{type(exc).__name__}: {exc}\n{traceback.format_exc()[-1000:]}"
        try:
            send_webhook({
                "project_id": project_id,
                "step": "EDITING",
                "status": "FAILED",
                "error_log": err_msg[:1500],
            })
        finally:
            raise


if __name__ == "__main__":
    main()
