# 🚀 AI Agent (Fullstack)

An end-to-end AI system with:

* 🧠 LLM-powered backend (Python)
* 💬 Streaming AI chat interface (Next.js)
* ⚙️ API + memory + agent logic
* 🐳 Dockerized deployment
* ☁️ Infrastructure setup (Terraform)

---

## 🧠 Architecture

Frontend (Next.js)
→ API (FastAPI / Python)
→ AI Agent (LLM + memory + tools)
→ Streaming response to UI

---

## ⚙️ Tech Stack

* **Frontend:** Next.js (TypeScript)
* **Backend:** Python (FastAPI)
* **LLM Integration:** OpenAI / Anthropic
* **Infra:** Docker + Terraform
* **Streaming:** Server-Sent Events / async

---

## 🚀 Features

* Real-time AI chat (streaming responses)
* Modular agent system (memory + tools)
* Clean separation: frontend / backend / infra
* Ready for deployment

---

## 📂 Project Structure

```
ai-frontend/   → Frontend UI (Next.js)
app/           → Backend logic (agent, API)
infra/         → Terraform infrastructure
Dockerfile     → Container setup
docker-compose.yml
```

---

## 🛠️ Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
cd ai-frontend && npm install
```

### 2. Add environment variables

Create `.env`:

```
OPENAI_API_KEY=your_key_here
```

### 3. Run backend

```bash
python app/api.py
```

### 4. Run frontend

```bash
cd ai-frontend
npm run dev
```

---

## 📸 Demo

(Add screenshots here later)

---

## 🔥 Future Improvements

* Tool-using agents
* Persistent memory (vector DB)
* Deployment (Vercel + backend API)
* Auth system

---

## 👤 Author

**Chisom Ujoatu**
