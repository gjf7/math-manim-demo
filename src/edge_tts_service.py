"""基于 edge-tts 的 manim-voiceover 自定义语音服务。"""

import asyncio
from pathlib import Path

import edge_tts
from manim_voiceover.helper import remove_bookmarks
from manim_voiceover.services.base import SpeechService


class EdgeTTSService(SpeechService):
    """使用微软 Edge 在线 TTS（免费、高质量神经网络语音）。"""

    def __init__(self, voice="zh-CN-XiaoxiaoNeural", rate="+0%", **kwargs):
        SpeechService.__init__(self, **kwargs)
        self.voice = voice
        self.rate = rate

    def generate_from_text(
        self, text: str, cache_dir: str = None, path: str = None, **kwargs
    ) -> dict:
        if cache_dir is None:
            cache_dir = self.cache_dir

        input_text = remove_bookmarks(text)
        input_data = {
            "input_text": input_text,
            "service": "edge_tts",
            "voice": self.voice,
            "rate": self.rate,
        }

        cached_result = self.get_cached_result(input_data, cache_dir)
        if cached_result is not None:
            return cached_result

        audio_path = path or (self.get_audio_basename(input_data) + ".mp3")

        async def _generate():
            comm = edge_tts.Communicate(input_text, self.voice, rate=self.rate)
            await comm.save(str(Path(cache_dir) / audio_path))

        asyncio.run(_generate())

        return {
            "input_text": text,
            "input_data": input_data,
            "original_audio": audio_path,
        }
