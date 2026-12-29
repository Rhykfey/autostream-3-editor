import asyncio
import os
import edge_tts


async def _synthesize(text: str, output_path: str, voice: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice)
    await communicate.save(output_path)


def generate_voiceover(text: str, output_path: str, voice: str = "id-ID-GadisNeural") -> str:
    clean_text = (text or "").strip() or "Selamat datang di AutoStream."
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    asyncio.run(_synthesize(clean_text, output_path, voice))
    return output_path
