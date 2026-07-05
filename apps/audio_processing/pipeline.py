import os
import whisper
import asyncio

class AudioProcessingPipeline:
    def __init__(self):
        """
        Initializes the local open-source OpenAI Whisper speech-to-text engine.
        Using the 'tiny' model provides an ultra-lightweight footprint.
        """
        print("[AUDIO] Initializing local OpenAI Whisper engine...")
        self.model = whisper.load_model("tiny")
        print("[AUDIO] Local Whisper tiny model loaded successfully.")

    async def transcribe_audio(self, file_path: str) -> str:
        """
        Ingests a local raw audio file path, normalizes it for Windows/FFmpeg compliance,
        and extracts the verified clinical text transcript.
        """
        # Force conversion to an absolute, normalized path string layout
        clean_path = os.path.abspath(os.path.normpath(file_path))

        if not os.path.exists(clean_path):
            print(f"[AUDIO ERROR] Target asset missing at: {clean_path}")
            return ""

        print(f"[AUDIO] Ingesting binary stream into local pipeline: {clean_path}")

        try:
            # Run Whisper's transcription inside a thread pool to avoid blocking FastAPI's async loop
            loop = asyncio.get_running_loop()

            # Using absolute path string explicitly to guarantee FFmpeg compatibility
            result = await loop.run_in_executor(
                None,
                lambda: self.model.transcribe(str(clean_path), fp16=False)
            )

            transcribed_text = result.get("text", "").strip()
            print("[AUDIO SUCCESS] Local transcription complete.")
            return transcribed_text

        except Exception as e:
            print(f"[AUDIO ERROR] Local pipeline operation failed: {str(e)}")
            raise Exception(f"Audio Processing service processing error: {str(e)}")