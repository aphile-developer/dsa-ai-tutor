
from database import (
    initialize_db,
    create_conversation,
    save_message,
    get_messages
)

initialize_db()

conversation_id = create_conversation("Understanding Stacks")

save_message(conversation_id, "user", "What is a stack?")

save_message(
    conversation_id,
    "assistant",
    "A stack is a Last In, First Out data structure."
)

messages = get_messages(conversation_id)

print("\nRetrieved conversation:")

for message in messages:
    print(message["role"], ":", message["content"])
