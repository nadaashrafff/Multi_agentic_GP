# LLM Provider Setup Guide

This project supports 4 LLM providers.

## 🆓 FREE Options (Recommended)

### Option 1: Ollama (Local & Private)

**Status:** ✅ Installed
**Requirement:** You must keep `ollama serve` running in a separate terminal!

1. **Start Server:**
   Open a NEW terminal and run:
   ```bash
   ollama serve
   ```

2. **Download Model:**
   In your main terminal run:
   ```bash
   ollama pull llama3.2
   ```

3. **Run App:**
   ```bash
   python3 main.py --llm ollama --model llama3.2 --query "Hello"
   ```

---

### Option 2: Groq (Free API)

**Status:** ❌ Missing API Key in .env

1. **Get Key:** https://console.groq.com
2. **Add to .env:**
   Open `.env` file and add:
   ```bash
   GROQ_API_KEY=your_key_starting_with_gsk_...
   ```
   (Do NOT put the key in this guide file!)

3. **Run App:**
   ```bash
   python3 main.py --llm groq --query "Hello"
   ```

---

## 💳 Paid Options

### Option 3: OpenAI
Add `OPENAI_API_KEY` to `.env`.

### Option 4: Anthropic
Add `ANTHROPIC_API_KEY` to `.env`.
