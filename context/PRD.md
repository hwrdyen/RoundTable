# PRD: Multi-Agent Psychology Website Demo

## 1. Purpose

The goal is to create an interactive psychology advice website where a user can share their recent problems and receive responses from **2–3 AI agents**, each with a distinct perspective (e.g., analytical, motivational, empathetic).

The system will:
- Demonstrate **multi-agent AI orchestration** (parallel, roundtable, or debate modes).
- Showcase how specialized AI personas can deliver **diverse advice**.
- Use **Gemini API** for cost-free model inference.
- Provide an engaging, avatar-based chat interface for demo purposes.

---

## 2. Scope

### In Scope
- Web application with a **chat interface**.
- 3 predefined AI agents:
  1. **Empathy Ellie** – Emotionally validating, warm responses.
  2. **Dr. Logic** – Analytical, thought-reframing advice.
  3. **Coach Alex** – Action-oriented, motivational advice.
- Multi-agent orchestration logic in backend (parallel and roundtable discussion modes).
- Display avatars and role labels for each agent.
- Persistent conversation for the session.

### Out of Scope
- Real therapeutic care or professional psychological services.
- User authentication / accounts (demo only).
- Long-term persistent storage beyond session.

---

## 3. Functional Requirements

### 3.1 User Stories
1. **As a user**, I want to type in my problem so the agents can give me advice.
2. **As a user**, I want to see multiple agents respond in different styles.
3. **As a user**, I want to know which agent is speaking through avatars/names.
4. **As a user**, I want to experience either:
   - Independent agent replies
   - Or a group discussion before the final answer
5. **As a user**, I want smooth and readable message animations.

---

### 3.2 Core Features

| Feature | Description | Priority |
|---------|-------------|----------|
| Chat UI | Text input box + message display area | High |
| Agent Avatars | Different icons, colors for each agent | High |
| Multi-Agent Backend | Python orchestration of agents using Gemini API | High |
| Parallel Mode | All agents reply independently to user query | High |
| Roundtable Mode | Agents talk to each other before replying | Medium |
| API Integration | Gemini API calls for all agent reasoning | High |
| Session Memory | Keep context for conversation within a session | Medium |
| Frontend Deployment | Host UI via Vercel | High |
| Backend Deployment | Host backend via Railway/Render | High |

---

## 4. Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| Performance | Responses should be generated in under 8 seconds for each turn. |
| Scalability | Must support at least 10 concurrent sessions in demo environment. |
| Reliability | The backend must handle API errors and return a graceful fallback message. |
| Security | Store API keys in environment variables; no exposure in frontend code. |
| UX | Messages should load progressively with typing animations. |
| Maintainability | Codebase should be modular, with separate files for agents, API logic, and frontend UI components. |

---

## 5. Tech Stack

### Frontend
- **Framework:** Next.js (React)
- **Styling:** Tailwind CSS
- **Animations:** Framer Motion
- **Deployment:** Vercel

### Backend
- **Framework:** FastAPI (Python)
- **Multi-Agent Orchestration:** LangChain (Python)
- **Workflow Management:** LangGraph (optional)
- **Model API:** Gemini API (Google Generative AI)
- **Deployment:** Railway or Render

---

## 6. Architecture Overview

```
[Frontend: Next.js + Tailwind + Framer Motion]
       ↓ (fetch user message via HTTPS)
[FastAPI Backend in Python]
       ↓
[LangChain Agent Manager]
   ├── Empathy Ellie (Gemini API, warm persona)
   ├── Dr. Logic (Gemini API, analytical persona)
   ├── Coach Alex (Gemini API, action-oriented persona)
       ↓
(Option A) Parallel → Send all agent responses to frontend
(Option B) Roundtable → Agents converse internally before sending combined reply
       ↓
[Frontend renders responses with avatars & animations]
```
