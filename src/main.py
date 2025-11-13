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

    print("\n=========================================")
    print(" Agent is running. Press Ctrl+C to exit.")
    print("=========================================")

    while True:
        try:
            user_input = listener.listen_for_voice()

            if user_input:
                print(f"\n> You: {user_input}")
                print("Agent is thinking...")
                response = agent_executor.invoke({"input": user_input})

                print("\n< Agent:")
                print(response.get("output", "Sorry, I could not process that."))
                print("----------------------------------------")
            else:
                pass

        except KeyboardInterrupt:
            print("\nExiting agent...")
            break
        except Exception as e:
            print(f"An unexpected error occurred in the main loop: {e}")

if __name__ == "__main__":
    main()