# MS Mail Manager

An open-source Microsoft Outlook email management application powered by local LLMs. Manage your emails using natural language commands with complete privacy and self-hosting.

## Features

- 🔐 **Secure OAuth**: Microsoft Identity Platform authentication
- 🤖 **AI-Powered**: Natural language email management using local LLMs
- 📧 **Full Email Management**: Read, send, delete, search, and organize emails
- 🏠 **Self-Hosted**: Your data stays on your machine
- 🔧 **Customizable**: Use any Ollama-compatible LLM model

## Tech Stack

### Frontend
- React 19 + TypeScript
- TailwindCSS for styling
- React Router for navigation
- Axios for API calls

### Backend
- FastAPI (Python)
- LangGraph for agent orchestration
- Ollama for local LLM inference
- Microsoft Graph API for email operations

## Prerequisites

1. **Microsoft Azure App Registration**
   - Create an app registration in [Azure Portal](https://portal.azure.com)
   - Add redirect URI: `http://localhost:5173/auth/callback`
   - Grant API permissions: `Mail.Read`, `Mail.ReadWrite`, `Mail.Send`, `User.Read`
   - Create a client secret

2. **Ollama**
   - Install [Ollama](https://ollama.ai)
   - Pull a model: `ollama pull llama3.2`

3. **Node.js 18+** and **Python 3.11+**

## Installation

### 1. Clone and Setup Environment

```bash
git clone <your-repo>
cd MSMailManager
```

### 2. Configure Environment Variables

Edit `.env` and `backend/.env` files with your Azure app credentials:

```env
CLIENT_ID=your-client-id
TENANT_ID=your-tenant-id
CLIENT_SECRET=your-client-secret
```

### 3. Install Backend Dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Install Frontend Dependencies

```bash
cd frontend
npm install
```

## Running the Application

### 1. Start Ollama

```bash
ollama serve
```

### 2. Start Backend (Terminal 1)

```bash
cd backend
source venv/bin/activate
python -m app.api
```

Backend runs on `http://localhost:8000`

### 3. Start Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

Frontend runs on `http://localhost:5173`

### 4. Use the Application

1. Navigate to `http://localhost:5173`
2. Click "Sign in with Microsoft"
3. Authenticate with your Outlook account
4. Start managing emails with natural language!

## Example Commands

- "Show me my latest 10 emails"
- "Search for emails from john@example.com"
- "Send an email to jane@example.com with subject 'Meeting' and body 'Let's meet tomorrow'"
- "Mark the first email as read"
- "Delete emails from newsletter@company.com"

## Project Structure

```
MSMailManager/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── services/
│   │   └── main.py
│   ├── venv/
│   └── requirements.txt
└── frontend/
    ├── public/
    ├── src/
    │   ├── components/
    │   ├── hooks/
    │   ├── pages/
    │   ├── App.tsx
    │   └── index.tsx
    └── package.json
```

