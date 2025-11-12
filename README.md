# Voice-Controlled-Desktop-Assistant

Here’s a complete **project plan and architecture** for building a **local autonomous AI agent** that runs in the background, launches on boot, and uses **Whisper for speech-to-text**, a **local LLM** for reasoning, and **LangChain** for orchestration.

---

## 🧠 Project Overview: Local Autonomous AI Agent

**Goal:**  
Create a fully offline AI agent that listens for voice commands, performs tasks like file organization, email summarization, or answering questions, and runs automatically on system startup.

---

## 🏗️ Architecture Overview

```plaintext
+---------------------+
|  User (Voice Input) |
+---------------------+
          ↓
+---------------------+
|   Whisper STT       | ← Speech-to-text
+---------------------+
          ↓
+---------------------+
|   LangChain Agent   | ← Orchestrates tools
+---------------------+
          ↓
+---------------------+
|   Local LLM (Ollama)|
+---------------------+
          ↓
+---------------------+
|   Task Executor     | ← Python tools (file ops, email, etc.)
+---------------------+
          ↓
+---------------------+
|   Response (TTS)    | ← Optional: Coqui or pyttsx3
+---------------------+
```

---

## 🧩 Core Components

| Component         | Tool/Library         | Purpose                                 |
|------------------|----------------------|-----------------------------------------|
| STT              | Whisper              | Convert voice to text                   |
| LLM              | Ollama (Mistral)     | Local reasoning and response generation |
| Orchestration    | LangChain + LangGraph| Agent logic and flow control            |
| Agent Framework  | LangChain Agent      | Tool-based autonomous behavior          |
| Task Tools       | Python scripts       | File ops, email, web scraping, etc.     |
| TTS (optional)   | Coqui, pyttsx3       | Speak responses                         |
| Deployment       | PyInstaller + Startup| Background service, auto-launch         |

---

## 🛠️ Development Plan

### Phase 1: Setup Environment
- Install Python, Whisper, LangChain, Ollama
- Download and run a local model (e.g., `ollama run mistral`)
- Set up LangChain with basic tools

### Phase 2: Build Core Agent
- Create LangChain agent with tools:
  - File organizer
  - Email summarizer
  - Web search (optional)
- Integrate Whisper for voice input
- Connect agent to LLM via LangChain

### Phase 3: Background Execution
- Convert script to `.exe` using PyInstaller
- Add to Windows Startup folder
- Use `pythonw.exe` or NSSM for silent background execution

### Phase 4: Optional Enhancements
- Add TTS for spoken responses
- Build a tray icon GUI with PyQt or Tkinter
- Add logging and error handling

---

## 🧠 Agent Logic Flow

```plaintext
1. Listen for voice input
2. Transcribe using Whisper
3. Pass text to LangChain agent
4. Agent selects tool based on intent
5. Tool executes task (e.g., organize files)
6. Return response (text or speech)
```

---

## 🚀 Deployment Strategy

- Package with PyInstaller
- Add shortcut to `shell:startup`
- Run as background service
- Monitor logs for performance

---

Would you like me to scaffold the folder structure and starter code for this agent next?
