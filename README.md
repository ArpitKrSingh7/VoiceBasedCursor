# Voice-Based Cursor 🎤🤖

An AI-powered voice assistant that can execute shell commands and help with file operations using natural language.

## Features

- 🎙️ Voice input via speech-to-text
- 🔊 Voice output via text-to-speech
- 🤖 GPT-4 powered command execution
- 💾 MongoDB-based conversation persistence
- 🛠️ Safe command execution in isolated workspace
- 🔄 Human-in-the-loop approval for dangerous operations

## Prerequisites

- Python 3.10+
- MongoDB (running locally or remote)
- OpenAI API key
- Audio input/output devices (for voice features)

## TechStack Used

- Langchain
- LangGraph
- PyMongo
- OpenAi Api with text to speech
- Google Voice Recognizer for speech to text

## DataBase Used

- MongoDB

## Installation

1. **Clone the repository:**

```bash
git clone https://github.com/ArpitKrSingh7/VoiceBasedCursor.git
cd VoiceBasedCursor
```

2. **Create virtual environment:**

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

3. **Install dependencies:**

```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**

```bash
cp .env.example .env
# Edit .env and add your API keys
```

5. **Start MongoDB:**

```bash
# Using Docker
docker run -d -p 27017:27017 --name mongodb \
  -e MONGO_INITDB_ROOT_USERNAME=admin \
  -e MONGO_INITDB_ROOT_PASSWORD=admin \
  mongo:latest

# Or use your local MongoDB installation
```

## Configuration

Create a `.env` file with the following variables:

```env
OPENAI_API_KEY=your_openai_api_key_here
MONGODB_URI=mongodb://admin:admin@localhost:27017/
```

## Usage

### Basic Chat Mode & Voice Mode

```bash
python -m app.main
```

### Human Assistance Resolution

When the assistant needs human approval:

```bash
python -m app.resolution
```

## Project Structure

```
VoiceBasedCursor/
├── app/
│   ├── graph.py              # LangGraph workflow definition
│   ├── main.py               # Main chat interface
│   ├── speech_to_text.py     # STT implementation
│   ├── text_to_speech.py     # TTS implementation
│   └── mongo_config.py       # MongoDB configuration
├── .env.example              # Environment variables template
├── .gitignore               # Git ignore rules
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Features in Detail

### Command Execution

The assistant can execute shell commands safely:

- Creates files and directories
- Runs Python scripts
- Manages file operations
- All operations isolated in `chatgpt_workspace/` directory

### Safety Features

- Confirmation required for destructive operations
- Timeout protection (30s max)
- Workspace isolation
- Human-in-the-loop for sensitive commands

### Conversation Persistence

- MongoDB-backed conversation history
- Thread-based conversation management
- Interrupt and resume capability

## Dependencies

Key libraries:

- `langgraph` - Workflow orchestration
- `langchain` - LLM framework
- `openai` - GPT-4 API
- `pymongo` - MongoDB client
- `sounddevice` - Audio I/O
- `python-dotenv` - Environment management

## Troubleshooting

### Audio Issues

```bash
pip install openai[voice_helpers]
# On Linux, you may need:
sudo apt-get install portaudio19-dev
```

### MongoDB Connection

```bash
# Check if MongoDB is running
sudo systemctl status mongod
# Or with Docker:
docker ps | grep mongodb
```

## License

MIT License - see LICENSE file for details

## Acknowledgments

- OpenAI for GPT-4 API
- LangChain team for the framework
- LangGraph for workflow management

## Contact

Your Name - [Arpit Kumar Singh](www.linkedin.com/in/arpit-kumar-singh-aks100606)

Project Link: [https://github.com/ArpitKrSingh7/VoiceBasedCursor.git](https://github.com/ArpitKrSingh7/VoiceBasedCursor.git)
