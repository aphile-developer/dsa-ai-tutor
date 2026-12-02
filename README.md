# DSA AI Tutor

An AI-powered Data Structures and Algorithms (DSA) tutor built with Python, FastAPI, Groq and SQLite.

The application allows users to ask programming questions, receive AI-generated explanations and maintain persistent conversation history.

This project is being developed incrementally, starting with the backend API. A Next.js frontend is planned for a future development stage.

## Features

- **AI-powered tutoring:** Ask questions about Data Structures and Algorithms.
- **Groq API integration:** Generate AI responses using available language models.
- **Persistent conversation memory:** Store conversations and messages using SQLite.
- **Conversation management:** Create and retrieve conversations.
- **REST API:** Expose functionality through FastAPI endpoints.
- **Input validation:** Validate incoming requests using Pydantic.

## Tech Stack

| Technology | Purpose |
| ---------- | ------------------------------- |
| Python     | Main programming language       |
| FastAPI    | Backend REST API                |
| Groq API   | AI-generated responses          |
| SQLite     | Persistent conversation storage |
| Pydantic   | Request validation              |
| Uvicorn    | ASGI server                     |

## Project Structure

```text
ai-agent/
│
├── main.py              # FastAPI application and endpoints
├── ai_service.py        # Groq AI integration
├── database.py          # SQLite database operations
├── groq_chatbot.py      # Original terminal chatbot
├── groq_models.py       # Model-related functionality
├── test_database.py     # Database testing
│
├── docs/
│   └── uml-diagram.png  # UML class diagram
│
├── requirements.txt     # Python dependencies
├── .env.example         # Example environment configuration
├── .gitignore           # Files excluded from Git
└── README.md            # Project documentation
```

The SQLite database file (`dsa_tutor.db`) is generated automatically when the application initializes.

## System Architecture (UML)

The following UML class diagram illustrates the structure of the backend, including the FastAPI application, AI service, database operations, Groq API and SQLite relationships.

![DSA AI Tutor UML Class Diagram](docs/uml-diagram.png)

## Prerequisites

Before running the project, install:

- Python 3.10 or later
- Git
- A Groq API key

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit your actual `.env` file or expose your API key publicly.

### 5. Start the backend server

```bash
python -m uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## API Documentation

FastAPI automatically generates interactive API documentation.

Open:

```text
http://127.0.0.1:8000/docs
```

### Available Endpoints

| Method | Endpoint                           | Description                    |
| ------ | ---------------------------------- | ------------------------------ |
| GET    | `/`                                | Welcome message                |
| GET    | `/health`                          | Check API health               |
| POST   | `/conversations`                   | Create a conversation          |
| GET    | `/conversations`                   | List conversations              |
| GET    | `/conversations/{conversation_id}` | Retrieve conversation messages |
| POST   | `/chat`                            | Send a message and receive an AI response |

### Example: Create a conversation

**POST** `/conversations`

Request:

```json
{
  "title": "Learning Binary Trees"
}
```

### Example: Send a message

**POST** `/chat`

Request:

```json
{
  "conversation_id": 3,
  "message": "Teach me what a binary tree is."
}
```

The API returns the user's question and the AI-generated answer.

## Database

The application uses SQLite to persist conversations and messages.

Two database tables are used:

**conversations**

- id
- title
- created_at

**messages**

- id
- conversation_id
- role
- content
- created_at

Each message belongs to a conversation through its `conversation_id`.

## Development Roadmap

- [x] Create the Groq-powered terminal chatbot.
- [x] Integrate SQLite for persistent conversation history.
- [x] Create the FastAPI application.
- [x] Integrate Groq with FastAPI.
- [x] Create conversations through the API.
- [x] Send messages through the API.
- [x] Retrieve conversation history.
- [ ] Delete conversations.
- [ ] Rename conversations.
- [ ] Implement streaming AI responses.
- [ ] Improve error handling and validation.
- [ ] Build a Next.js frontend.
- [ ] Connect the frontend to the FastAPI backend.
- [ ] Deploy the complete application.

## Future Development

The planned frontend will use:

- Next.js
- React
- Tailwind CSS

The frontend will communicate with the FastAPI backend to provide a complete chatbot experience.

## Author

Developed as a practical software development and AI integration project.
## Application Screenshot

Here is a preview of the DSA AI Tutor interface:

![DSA AI Tutor Interface](docs/screenshots/dsa-tutor-interface.webp)