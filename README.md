# Gemini Chatbot with SQLite and Streamlit

This project implements a smart conversational chatbot using:
- **Google's Gemini AI API** for natural language processing
- **SQLite** for conversation storage and retrieval
- **Streamlit** for the user interface

## Features

- Conversational interface with Gemini AI
- Persistent storage of all conversations in SQLite
- Recall and summarize the last five conversations
- Session-based conversation management
- Clean and responsive Streamlit interface

## Setup Instructions

### 1. Prerequisites

Make sure you have Python 3.8+ installed. Then install the required packages:

```bash
pip install streamlit google-generativeai sqlite3 python-dotenv
```

### 2. Get a Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create an account if you don't have one
3. Generate a new API key

### 3. Configuration

Create a `.env` file in the project directory with your API key:

```
GEMINI_API_KEY=your_api_key_here
```

Alternatively, you can enter your API key directly in the app's sidebar.

### 4. Run the Application

Start the Streamlit app:

```bash
streamlit run app.py
```

The app will open in your default web browser, typically at `http://localhost:8501`.

## How to Use

1. **Chat Interface**: Type your messages in the chat input at the bottom of the screen.

2. **Recall Feature**: Click the "Summarize Recent Conversations" button in the sidebar to generate a summary of your recent conversations.

3. **Clear Chat**: Use the "Clear Chat" button to start a new conversation session.

4. **API Configuration**: If needed, update your Gemini API key in the "API Configuration" expander in the sidebar.

## How It Works

### Conversation Storage

- Each user session creates a unique session ID
- Messages are stored in SQLite with timestamps and role information
- Conversations are organized hierarchically for easy retrieval

### Summary Generation

When you click the "Summarize Recent Conversations" button:
1. The app retrieves your most recent conversations from the database
2. It prompts the Gemini model to generate a concise summary
3. The summary is displayed and also stored in the database for future reference

### Database Schema

The application uses two main tables:
- `conversations`: Stores session IDs and conversation metadata
- `messages`: Stores individual messages with references to their conversations

## Customization

You can modify the following aspects of the chatbot:
- Gemini model version in `model = genai.GenerativeModel('gemini-pro')`
- Number of recalled conversations in `limit` parameter of `get_recent_conversations()`
- UI elements in the Streamlit interface

## Troubleshooting

- **API Key Issues**: Verify your API key is correct in the .env file or enter it directly in the sidebar
- **Database Errors**: If you encounter database issues, try deleting the `chatbot.db` file and restarting
- **Model Limitations**: Be aware of the Gemini API's usage limits and response guidelines

## Future Enhancements

Potential improvements for this chatbot:
- Add authentication system
- Implement conversation tagging and categorization
- Add option to export conversations
- Create visualization of conversation patterns
- Implement memory management for longer contexts
