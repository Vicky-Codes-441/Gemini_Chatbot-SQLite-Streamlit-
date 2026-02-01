import streamlit as st 
import sqlite3 
import datetime 
import google.generativeai as genai 
import os 
from dotenv import load_dotenv 
from typing import Any, Dict, List
# dotenv is used to load environment variables from a .env file

# Load environment variables from .env file
load_dotenv() 

# Configure the Gemini API Key 
os.environ["GEMINI_API"] = os.getenv("GEMINI_API")
# Initialize the Gemini Model 
genai.configure(api_key = os.environ["GEMINI_API"]) 
model = genai.GenerativeModel(model_name="gemini-2.5-pro") 

#Database setup  
def init_db(): 
    conn = sqlite3.connect('chatbot.db') 
    cursor = conn.cursor() 

    # Create conversation table 
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS conversations(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   session_id TEXT NOT NULL, 
                   timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                   summary TEXT  
                   
    )
""") 
    
    # Create messages table 
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        conversation_id INTEGER, 
        role TEXT NOT NULL, 
        content TEXT NOT NULL, 
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, 
        FOREIGN KEY (conversation_id) REFERENCES conversations (id)
    )                 
""") 
    conn.commit() 
    conn.close() 



def store_message(session_id: str, role: str, content: str)->None: 
    conn = sqlite3.connect("chatbot.db") 
    cursor = conn.cursor() 

    # Get current conversation id or create new one 
    cursor.execute("SELECT id FROM conversations WHERE session_id = ? ORDER BY timestamp DESC LIMIT 1", (session_id,) ) 
    # These values should be passed as tuples
    result = cursor.fetchone() 

    if result is None: 
        # Create a new conversation 
        cursor.execute("INSERT INTO conversations (session_id) VALUES (?)", (session_id, ))
        conversation_id = cursor.lastrowid 
    else: 
        conversation_id = result[0] 

    #Store the message in the se table 
    cursor.execute("INSERT INTO messages (conversation_id, role, content) VALUES (?,  ?,  ?)", (conversation_id, role, content)) 

    conn.commit()
    conn.close()  

def get_content_conversation(session_id: str, limit: int = 5)->List[Dict[str, Any]]: 
    conn = sqlite3.connect("chatbot.db") 
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor() 

    # Get recent conversation IDs 
    cursor.execute("""
SELECT id, timestamp FROM conversations
WHERE session_id = ? 
ORDER BY timestamp DESC
LIMIT ?
""", (session_id, limit)) 
    
    conversations = [] 
    for conv_row in cursor.fetchall():
        conv_id = conv_row["id"] 

        # Get messages from this conversation 
        cursor.execute("""
SELECT role, content FROM messages 
WHERE conversation_id = ?
ORDER BY timestamp ASC
""", (conv_id, )) 
        
        messages = []
        for msg in cursor.fetchall():
            messages.append({
                "role": msg["role"],
                "content": msg["content"] 
        }) 

        conversations.append({ 
            "id": conv_id,
            "timestamp": conv_row["timestamp"],
            "messages": messages
        }) 

    conn.close()
    return conversations 


def store_conversation_summary(session_id:str, conv_id:int, summary:str)->None: 
    conn = sqlite3.connect("chatbot.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE conversations SET summary = ? WHERE id = ?", (summary, conv_id)) 
    conn.commit()
    conn.close() 


#-----------------------------------------------------  
def summarize_conversations(conversations:List[Dict[str, Any]])->str:
    if not conversations: 
        return "No recent conversations found." 
    
    # Format Conversation for the model 
    conversation_texts = []
    for idx, conv in enumerate(conversations): 
        conv_text = f"Conversation {idx+1} ({conv['timestamp']}:\n" 
        for msg in conv["messages"]: 
            conv_text += f"{msg["role"].upper()}: {msg["content"]}\n"
        conversation_texts.append(conv_text) 


    prompt = f""" 
Please provide a concise summary of the following recent conversations: {'\n\n'.join(conversation_texts)} 
Focus on key topics discussed, questions asked, and imformation provided. 
Highlight any recurring themes or important points. 
""" 
    response = model.generate_content(prompt) 
    return response.text 

def chat_with_gemini(prompt:str, chat_history:List[Dict[str, str]])->str: 
    try: 
        messages = []
        for msg in chat_history: 
            if msg["role"] == "user":
                messages.append({"role":"user", "parts": [msg["content"]]})
            else:
                messages.append({"role":"model", "parts": [msg["content"]]}) 

        # Add current prompt 
        messages.append({"role":"user", "parts":[prompt]}) 

        #Generate response from Gemini 
        chat = model.start_chat(history = messages[:-1]) 
        response = chat.send_message(prompt) 
        return response.text

    except Exception as e: 
        return f"Error communication with Gemini API: {str(e)}" 
    
#-----------------------------------------------------   
# Streamlit UI 
def main(): 
    st.set_page_config(page_title = "Charvi's little Bot", page_icon = "icons/Bot-Icon.png")  
    st.title("Gemini AI Chatbot")

    #Initialize database 
    init_db() 



    #State variables: With respect ot some type of configuration 
    #Initiazlize sessions state for chat history and session ID 
    if "session_id" not in st.session_state: 
        st.session_state.session_id = datetime.datetime.now().strftime("%Y%m%d%H%M%S") 

    if "chat_history" not in st.session_state: 
        st.session_state.chat_history = [] 

    # Chat input Area 
    # Store in "container": An are where small widget are saved 
    with st.container(): 
        user_input = st.chat_input("Type your message here: ") 

        if user_input: 
            # Add user message to chat history 
            st.session_state.chat_history.append({"role":"user", "content": user_input}) 
            store_message(st.session_state.session_id, "user", content = user_input) 

            # Get response from Gemini 
            with st.spinner("Thinking..."): 
                response =  chat_with_gemini(user_input, st.session_state.chat_history) 

            # Add assistant response to chat history 
            st.session_state.chat_history.append({"role": "assistant", "content": response}) 
            store_message(st.session_state.session_id, "assistant", response)  

    # Display chat history 
    for message in st.session_state.chat_history: 
        with st.chat_message(message["role"]): 
            st.write(message["content"]) 

    # Sidebar with recall feature 
    with st.sidebar: 
        st.title("Conversation Recall") 
        
        if st.button(" Summarize Recent Conversation"): 
            with st.spinner("Generating summary"):
                # Get Recent Conversations 
                recent_convos = get_content_conversation(st.session_state.session_id) 

                # Generate Summary 
                summary = summarize_conversations(recent_convos)

                # Store summary for most recent conversations 
                if recent_convos: 
                    store_conversation_summary(
                        st.session_state.session_id,
                        recent_convos[0]["id"],
                        summary 
                        
                    ) 

                #Display summary 
                st.subheader("Summary of your Recent Conversations") 
                st.write(summary)

        # Clear chat button 
        if st.button("Clear Chat"):
            st.session_state.chat_history = []
            st.session_state.session_id = (
                datetime.datetime.now() . strftime("%Y%m%d%H%M%S")
            )
            st.rerun() 








if __name__ == "__main__": 
    main()









