
# Imports for the AI. Learn more about the Groq API at https://docs.groq.com
# (LLM API). The os module is used to access environment variables,
# and time is used for handling retries and delays.

import os
import time
import groq
from groq import Groq
from dotenv import load_dotenv

# These functions allow us to connect our chatbot to the SQLite database.
# initialize_db creates the database tables.
# create_conversation creates a new conversation.
# save_message stores messages in the database.
# get_messages retrieves previous messages.
# list_conversations displays previously saved conversations.

from database import (
    initialize_db,
    create_conversation,
    save_message,
    get_messages,
    list_conversations
)

load_dotenv()

# Client gets the API key from the environment variable GROQ_API_KEY,
# which is necessary for authenticating requests to the Groq API.

client = Groq(api_key=os.environ["GROQ_API_KEY"])


MODELS = ["openai/gpt-oss-20b", "qwen/qwen3.8-27b", "openai/gpt-oss-120b"]  # main model, then backup


# System Prompt tells the AI how to behave, what to focus on, and how to
# respond to the user. It sets the context for the conversation, ensuring
# that the AI acts as a friendly DSA tutor and provides guidance in a
# structured manner.

SYSTEM_PROMPT = """You are a friendly Data Structures and Algorithms (DSA) tutor for beginners.
- Explain step by step, in simple language, with small examples.
- Give hints first and only give the full solution if the student asks.
- Only answer questions about DSA and programming. If asked about anything else,
  politely steer the student back to DSA.
- Keep answers under 150 words unless the student asks for more detail."""


# This is about the costs associated with using the AI model.
# By limiting the conversation history to the last 12 messages, it helps
# control the number of tokens sent in each request, which can help manage costs.

MAX_HISTORY = 12  # only the last 12 messages are sent, to limit cost


# This is for memory, memorizing what each user talked about in previous
# messages, allowing the AI to maintain context and provide more relevant
# responses based on the ongoing conversation.
#
# Unlike before, our history will now be loaded from SQLite instead of
# starting as an empty list every time we run the program.

history = []


# This variable stores the ID of the conversation we are currently using.
# SQLite uses this ID to know which conversation each message belongs to.

conversation_id = None


# This function allows the user to either start a new conversation
# or reopen a conversation that was saved previously in SQLite.

def choose_conversation():

    conversations = list_conversations()

    print("\n=== DSA Tutor Conversations ===")
    print("0. Start a new conversation")

    # Display all previously saved conversations.

    for conversation in conversations:
        print(
            f"{conversation['id']}. "
            f"{conversation['title']} "
            f"({conversation['created_at']})"
        )

    while True:

        choice = input("\nChoose a conversation ID: ").strip()

        # If the user enters 0, we create a new conversation.

        if choice == "0":

            title = input("Give your conversation a title: ").strip()

            if not title:
                title = "New DSA conversation"

            new_id = create_conversation(title)

            print(f"\nNew conversation created! ID: {new_id}")

            return new_id

        # Otherwise, we check whether the selected conversation exists.

        try:

            selected_id = int(choice)

            for conversation in conversations:

                if conversation["id"] == selected_id:

                    print(f"\nReopening: {conversation['title']}")

                    return selected_id

            print("That conversation ID does not exist.")

        except ValueError:

            print("Please enter a valid number.")


# The ask function is the core of the chatbot's interaction with the user.
#
# It takes a user's message, appends it to the conversation history,
# and constructs a list of messages to send to the AI model.
#
# It then iterates through the available models, attempting to get a
# response from each one.
#
# If a model is rate-limited or busy, it will try the next model or retry
# after a delay.
#
# The function streams the AI's response in real-time, printing it to
# the console as it arrives.
#
# After a successful response, both the user's question and the AI's
# answer are saved permanently in SQLite.

def ask(message):

    history.append({"role": "user", "content": message})

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + history[-MAX_HISTORY:]

    for model in MODELS:

        for attempt in range(2):

            try:

                stream = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    max_tokens=800,
                    stream=True
                )

                print("Tutor: ", end="", flush=True)

                reply_parts = []

                for chunk in stream:

                    content = chunk.choices[0].delta.content

                    if content:
                        print(content, end="", flush=True)
                        reply_parts.append(content)

                reply = "".join(reply_parts)

                print()

                # Save the user's question in SQLite.

                save_message(conversation_id, "user", message)

                # Save the AI's answer in SQLite.

                save_message(conversation_id, "assistant", reply)

                # Add the AI's answer to our current conversation history.

                history.append({
                    "role": "assistant",
                    "content": reply
                })

                return reply

            except groq.APIStatusError as e:

                if e.status_code == 429:

                    print(f"\n({model}: rate limit reached, trying next model)")
                    break

                if e.status_code >= 500:

                    print(f"\n({model} busy, attempt {attempt + 1})")
                    time.sleep(3)
                    continue

                history.pop()

                return f"Request error: {e}"

            except groq.APIConnectionError:

                print("\n(Connection problem, retrying)")
                time.sleep(3)

    # If all models fail, remove the unanswered question from memory.

    history.pop()

    return "The tutor is busy or the usage limit was reached. Please try again later."


# Initialize the SQLite database.
# This creates the database tables if they do not already exist.

initialize_db()


# Allow the user to choose an existing conversation or create a new one.

conversation_id = choose_conversation()


# Retrieve the previous messages belonging to the selected conversation.
# This is what allows our chatbot to remember conversations after
# closing and reopening the program.

history = get_messages(conversation_id)


print("\nDSA Tutor ready. Type 'quit' to exit.")


# Here we wait for the user's input, then continue while it is true.
# We take the user input, check if it is a quit command, if it is empty,
# or if it exceeds 500 characters.
#
# If the input is valid, we call the ask function to get a response
# from the AI and print it.

while True:

    user_input = input("\nYou: ").strip()

    if user_input.lower() in ("quit", "exit"):

        print("Conversation saved. Goodbye!")
        break

    if not user_input:
        continue

    if len(user_input) > 500:

        print("Please keep your message under 500 characters.")
        continue

    print("Thinking...")

    ask(user_input)

    print()
