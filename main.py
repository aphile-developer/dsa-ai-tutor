# FastAPI helps us create HTTP endpoints.
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
import json
from pathlib import Path

# BaseModel helps us validate data sent to our API.
from pydantic import BaseModel, Field

# Import our database functions.
from database import (
    initialize_db,
    create_conversation,
    save_message,
    get_messages,
    list_conversations
)
# Import our AI service.
from ai_service import generate_reply, stream_reply

# Create the FastAPI application.
app = FastAPI()

# Make sure our database and tables exist.
initialize_db()

# Define the structure of data sent to our chat endpoint.
class ChatRequest(BaseModel):
    conversation_id: int
    message: str = Field(min_length=1, max_length=500)

# Define the data needed to create a new conversation.
class ConversationRequest(BaseModel):
    title: str = Field(
        default="New conversation",
        min_length=1,
        max_length=100
    )

# Serve the chat page from the static folder.
@app.get("/")
def home():

    return FileResponse(Path(__file__).with_name("static") / "index.html")

# Check whether our API is working.
@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }

# Retrieve all saved conversations.
@app.get("/conversations")
def get_all_conversations():

    return list_conversations()

# Receive a user's message and generate an AI response.
@app.post("/chat")
def chat(request: ChatRequest):

    # Check whether the requested conversation exists.
    conversations = list_conversations()

    conversation_exists = any(
        conversation["id"] == request.conversation_id
        for conversation in conversations
    )

    if not conversation_exists:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    # Retrieve previous messages from SQLite.
    history = get_messages(request.conversation_id)

    # Add the new user message to the conversation history.
    history.append({
        "role": "user",
        "content": request.message
    })

    try:
        # Ask our AI service to generate an answer.
        answer = generate_reply(history)

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="The AI service is temporarily unavailable."
        )

    # Save the user's message and AI response in SQLite.
    save_message(request.conversation_id, "user", request.message)
    save_message(request.conversation_id, "assistant", answer)

    # Return the response as JSON.
    return {
        "conversation_id": request.conversation_id,
        "question": request.message,
        "answer": answer
    }

    # Retrieve all saved conversations.
@app.get("/conversations")
def get_all_conversations():

    return list_conversations()



# Stream the AI's answer piece by piece while it is being written.
@app.post("/chat/stream")
def chat_stream(request: ChatRequest):

    conversations = list_conversations()

    conversation_exists = any(
        conversation["id"] == request.conversation_id
        for conversation in conversations
    )

    if not conversation_exists:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    history = get_messages(request.conversation_id)

    history.append({
        "role": "user",
        "content": request.message
    })

    pieces = stream_reply(history)

    # Wait for the first piece, so we can still send a normal error
    # if the AI service is down.
    try:
        first = next(pieces)

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="The AI service is temporarily unavailable."
        )

    def event_stream():
        answer = [first]
        yield json.dumps({"delta": first}) + "\n"

        try:
            for piece in pieces:
                answer.append(piece)
                yield json.dumps({"delta": piece}) + "\n"

        except Exception:
            yield json.dumps({
                "error": "The reply was interrupted. Please try again."
            }) + "\n"
            return

        # Save only after the full answer has arrived.
        save_message(request.conversation_id, "user", request.message)
        save_message(request.conversation_id, "assistant", "".join(answer))

        yield json.dumps({"done": True}) + "\n"

    return StreamingResponse(
        event_stream(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    )


# Create a new conversation.
@app.post("/conversations")
def create_new_conversation(request: ConversationRequest):

    # Save the new conversation in SQLite.
    conversation_id = create_conversation(request.title)

    # Return the newly created conversation details.
    return {
        "conversation_id": conversation_id,
        "title": request.title,
        "message": "Conversation created successfully."
    }


# Retrieve all messages belonging to one conversation.
@app.get("/conversations/{conversation_id}")
def get_conversation(conversation_id: int):

    # Get all saved conversations.
    conversations = list_conversations()

    # Check whether this conversation exists.
    conversation_exists = any(
        conversation["id"] == conversation_id
        for conversation in conversations
    )

    if not conversation_exists:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    # Retrieve the conversation's messages from SQLite.
    messages = get_messages(conversation_id)

    return {
        "conversation_id": conversation_id,
        "messages": messages
    }