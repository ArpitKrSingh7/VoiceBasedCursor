import asyncio
from langgraph.checkpoint.mongodb import MongoDBSaver
from app.graph import create_chat_graph
from app.speech_to_text import stt
from app.mongo_config import MongoDB_URI, config
from app.text_to_speech import tts

def main():


    """
    Main function to run the chatbot.

    This function will run an infinite loop, prompting the user for input
    and then streaming the input through the chat graph. After the stream
    ends, it will extract the AI's text message from the stream and then
    send the AI's text to the text-to-speech (TTS) function.

    The user can choose to give voice input or text input. If the user chooses
    voice input, the function will use the speech-to-text (STT) function
    to convert the user's audio to text. If the user chooses text input,
    the function will use the user's input directly.

    When the user wants to exit the program, they can type 'exit' and press
    enter.
    """
    
    with MongoDBSaver.from_conn_string(MongoDB_URI) as checkpointer:
        graph = create_chat_graph(checkpointer)

        while True:
            user_query = ""
            route = input("Do you want to give voice input? (yes/no/exit): ").strip().lower()
            if route == "exit":
                break

         
            if route == "yes":
                user_query = stt()
                if user_query.strip() == "":
                    print("Could not understand audio, please try again.")
                    continue
                print("You said:", user_query)
            else:
                user_query = input("> ")

            ai_message = "" 

           
            for events in graph.stream(
                input={"messages": [{"role": "user", "content": user_query}]},
                config=config,
                stream_mode="values",
            ):
                if "messages" in events:
                    last_msg = events["messages"][-1]
                    last_msg.pretty_print()

                   
                    if last_msg.type == "ai":
                        content = last_msg.content
                        if isinstance(content, list):
                            text_parts = [c.get("text", "") for c in content if "text" in c]
                            ai_message = "".join(text_parts)
                        elif isinstance(content, str):
                            ai_message = content


            if ai_message:
                print("\n  Speaking AI reply...\n")
                asyncio.run(tts(ai_message)) 

if __name__ == "__main__":
    main()
