import os
import textwrap

# --- MODIFIED ---
# File paths are now relative to the current directory, not a sub-folder.
project_files = {
    "requirements.txt": textwrap.dedent("""
        # Core AI and Orchestration
        langchain
        langchain-community
        langchain-core
        ollama

        # Speech-to-Text
        openai-whisper
        sounddevice
        scipy

        # Utilities
        python-dotenv
        
        # Optional, but recommended for robustness
        ffmpeg-python
    """).strip(),

    "run_agent.bat": textwrap.dedent("""
        @echo off
        REM This script runs the agent inside the 'local-agent-env' conda environment.
        REM Make sure you have created this environment first as per the setup instructions.
        
        ECHO Starting Local AI Agent using Conda environment 'local-agent-env'...
        
        conda run -n local-agent-env python src/main.py
        
        pause
    """).strip(),

    "src/utils/config.py": textwrap.dedent("""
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
    """).strip(),

    "src/services/llm_service.py": textwrap.dedent("""
        # src/services/llm_service.py

        from langchain_community.llms import Ollama
        from src.utils.config import LLM_MODEL, OLLAMA_BASE_URL

        def get_llm():
            \"\"\"
            Initializes and returns the Ollama LLM instance.
            \"\"\"
            print(f"Initializing LLM with model: {LLM_MODEL}")
            llm = Ollama(
                model=LLM_MODEL,
                base_url=OLLAMA_BASE_URL
            )
            return llm
    """).strip(),

    "src/services/stt_service.py": textwrap.dedent("""
        # src/services/stt_service.py

        import whisper
        import sounddevice as sd
        import numpy as np
        from scipy.io.wavfile import write
        import tempfile
        import os

        from src.utils.config import WHISPER_MODEL, ENERGY_THRESHOLD, RECORD_TIMEOUT, PHRASE_TIMEOUT

        class VoiceListener:
            def __init__(self):
                print("Initializing Whisper STT service...")
                self.model = whisper.load_model(WHISPER_MODEL)
                self.temp_dir = tempfile.mkdtemp()
                self.audio_path = os.path.join(self.temp_dir, "temp_audio.wav")
                self.samplerate = 16000  # Whisper works best with 16kHz
                self.phrase_time = None
                print(f"Whisper '{WHISPER_MODEL}' model loaded. Ready to listen.")

            def listen_for_voice(self):
                \"\"\"
                Listens for a voice command and returns the transcribed text.
                \"\"\"
                print("\\nListening for a command...")
                
                audio_data = []
                is_speaking = False
                
                with sd.InputStream(samplerate=self.samplerate, channels=1, dtype='int16') as stream:
                    while True:
                        audio_chunk, overflowed = stream.read(1024)
                        # Simple energy calculation
                        energy = np.linalg.norm(audio_chunk) / 100.0

                        if is_speaking:
                            audio_data.append(audio_chunk)
                            if energy < ENERGY_THRESHOLD:
                                if self.phrase_time is None:
                                    self.phrase_time = np.datetime64('now')
                                
                                time_since_last_sound = (np.datetime64('now') - self.phrase_time).astype('timedelta64[s]').astype(float)
                                if time_since_last_sound > PHRASE_TIMEOUT:
                                    print("Silence detected, processing command...")
                                    break
                            else:
                                self.phrase_time = None
                        
                        elif energy > ENERGY_THRESHOLD:
                            print("Speaking detected!")
                            is_speaking = True
                            audio_data.append(audio_chunk)

                if not audio_data:
                    print("No audio recorded.")
                    return None

                full_audio = np.concatenate(audio_data, axis=0)
                write(self.audio_path, self.samplerate, full_audio)

                try:
                    result = self.model.transcribe(self.audio_path, fp16=False)
                    text = result['text'].strip()
                    if text: # Only return if transcription is not empty
                        print(f"Transcription: '{text}'")
                        return text
                    else:
                        return None
                except Exception as e:
                    print(f"Error during transcription: {e}")
                    return None
    """).strip(),

    "src/agent_core/tools.py": textwrap.dedent("""
        # src/agent_core/tools.py

        from langchain.tools import tool
        import os
        import datetime

        @tool
        def get_current_time() -> str:
            \"\"\"
            Returns the current date and time as a formatted string.
            Use this tool when you need to know the current time.
            \"\"\"
            return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        @tool
        def list_files_in_directory(directory: str = ".") -> str:
            \"\"\"
            Lists all files and directories in a specified path.
            The default path is the current working directory.
            Use this to understand the contents of a folder.
            Example: 'List the files in the src directory'
            \"\"\"
            try:
                # Sanitize input to prevent directory traversal attacks
                safe_directory = os.path.abspath(directory)
                if not safe_directory.startswith(os.path.abspath(".")):
                    return "Error: Access denied. You can only list files within the project directory."

                files = os.listdir(safe_directory)
                if not files:
                    return f"The directory '{safe_directory}' is empty."
                return f"Files in '{safe_directory}':\\n" + "\\n".join(files)
            except FileNotFoundError:
                return f"Error: The directory '{safe_directory}' was not found."
            except Exception as e:
                return f"An error occurred: {e}"

        # We will add more tools here later, like file organization, email summarization, etc.
        ALL_TOOLS = [get_current_time, list_files_in_directory]
    """).strip(),

    "src/agent_core/agent.py": textwrap.dedent("""
        # src/agent_core/agent.py

        from langchain import hub
        from langchain.agents import create_react_agent, AgentExecutor
        from langchain_core.prompts import PromptTemplate

        from src.services.llm_service import get_llm
        from src.agent_core.tools import ALL_TOOLS
        from src.utils.config import VERBOSE_AGENT

        def create_agent_executor():
            \"\"\"
            Creates and returns the LangChain agent executor.
            \"\"\"
            llm = get_llm()
            
            # Get a pre-built prompt template from LangChain Hub
            # This prompt is designed for ReAct (Reasoning and Acting) agents
            prompt = hub.pull("hwchase17/react")

            # Create the agent by binding the LLM with the tools
            agent = create_react_agent(llm, ALL_TOOLS, prompt)
            
            # Create the executor that will run the agent
            agent_executor = AgentExecutor(
                agent=agent, 
                tools=ALL_TOOLS, 
                verbose=VERBOSE_AGENT,
                handle_parsing_errors=True, # Gracefully handle cases where the LLM output isn't perfect
                max_iterations=5 # Add a safeguard against infinite loops
            )
            
            return agent_executor
    """).strip(),

    "src/main.py": textwrap.dedent("""
        # src/main.py

        from src.agent_core.agent import create_agent_executor
        from src.services.stt_service import VoiceListener

        def main():
            print("--- Local Autonomous AI Agent ---")
            
            try:
                agent_executor = create_agent_executor()
                print("Agent executor created successfully.")
            except Exception as e:
                print(f"ERROR: Could not create agent executor: {e}")
                print("Please ensure Ollama is running and the model is available.")
                return

            try:
                listener = VoiceListener()
            except Exception as e:
                print(f"ERROR: Could not initialize voice listener: {e}")
                print("Please ensure you have a microphone connected and 'ffmpeg' is installed.")
                return

            print("\\n=========================================")
            print(" Agent is running. Press Ctrl+C to exit.")
            print("=========================================")
            
            while True:
                try:
                    user_input = listener.listen_for_voice()

                    if user_input:
                        print(f"\\n> You: {user_input}")
                        print("Agent is thinking...")
                        response = agent_executor.invoke({"input": user_input})
                        
                        print("\\n< Agent:")
                        print(response.get("output", "Sorry, I could not process that."))
                        print("----------------------------------------")
                    else:
                        pass

                except KeyboardInterrupt:
                    print("\\nExiting agent...")
                    break
                except Exception as e:
                    print(f"An unexpected error occurred in the main loop: {e}")

        if __name__ == "__main__":
            main()
    """).strip(),
    
    # Add empty __init__.py files to make directories Python packages
    "src/__init__.py": "",
    "src/agent_core/__init__.py": "",
    "src/services/__init__.py": "",
    "src/utils/__init__.py": "",
}

def create_project():
    """Creates the project structure from the project_files dictionary."""
    print("🚀 Starting project scaffolding in the current directory...")

    for file_path, content in project_files.items():
        directory = os.path.dirname(file_path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Created: {file_path}")
        except IOError as e:
            print(f"❌ Error creating file {file_path}: {e}")

    # --- MODIFIED FOR CONDA & CURRENT DIRECTORY ---
    print("\n🎉 Project scaffolding complete! 🎉")
    print("\n--- Next Steps (for Conda users) ---")
    print("1. Create and activate a new Conda environment:")
    print("   conda create --name local-agent-env python=3.10 -y")
    print("   conda activate local-agent-env")
    print("\n2. Install the required packages:")
    print("   pip install -r requirements.txt")
    print("\n3. Make sure Ollama is running (it seems you already have this covered).")
    print("\n4. Run the agent:")
    print("   (Windows): run_agent.bat")
    print("   (macOS/Linux): python src/main.py")
    print("--------------------")

if __name__ == "__main__":
    create_project()