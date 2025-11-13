# src/utils/config.py

# --- LLM Configuration ---
# The model name to use with Ollama
LLM_MODEL = "llama3:latest" # <-- MODIFIED to use your available model
# The base URL for the Ollama API
OLLAMA_BASE_URL = "http://localhost:11434"

# --- Speech-to-Text (Whisper) Configuration ---
# The Whisper model to use (e.g., "tiny", "base", "small", "medium", "large")
WHISPER_MODEL = "base"
# Energy threshold for detecting speech. Higher values mean less sensitivity.
# You might need to adjust this based on your microphone and environment.
ENERGY_THRESHOLD = 1000 
# Seconds of silence to wait before considering the phrase complete.
RECORD_TIMEOUT = 2
# Seconds of silence after a phrase is detected to stop recording.
PHRASE_TIMEOUT = 3

# --- General ---
# Set to True to see detailed logs from the agent
VERBOSE_AGENT = True