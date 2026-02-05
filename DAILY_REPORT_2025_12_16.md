# Daily Work Log: December 16, 2025

## 1. UI & Layout Overhaul
**Objective:** Improve usability by prioritizing the chat interface over the scenario status panel.

### Changes Implemented:
- **Grid Layout Restructuring:**
  - Adjusted the main CSS grid split.
  - Significantly expanded the **Chatbot Interface** (Left Panel) to occupy the majority of the screen. This eliminates unnecessary scrolling and makes the conversation flow more natural.
  - Reduced the **Scenario Panel** (Right Panel) to a compact side column. Since this panel is primarily for downloading generated JSONs and viewing trip estimates, it does not need to be dominant.
- **Visual Improvements:**
  - Enhanced the chat container constraints to ensure messages use the available width effectively.

## 2. Architecture Strategy: Llama 3.2 vs. Google Gemini
**Objective:** Evaluate the best LLM backend for Arabic support and complex agent reasoning, based on professor's feedback.

### Analysis:
- **Current State:** Using `Llama 3.2` locally via Ollama.
- **Identified Limitations:** 
  - Llama 3.2 (especially smaller parameter versions) struggles with complex Arabic nuances and dialects (Egyptian/Cairo context).
  - "Brain" logic for tool selection (Geocoding vs. Arabic Street Lookup) requires high adherence to instructions, which can be inconsistent in smaller local models.

### Recommendation: Switch to Google Gemini (Pro/Flash)
- **Why:**
  - **Superior Arabic Support:** Gemini is trained on a massive multilingual corpus, handling Arabic grammar and Cairo street names significantly better.
  - **Reasoning Capability:** Better at following the complex `if/else` logic required for the sim workflow (e.g., "If street name lookup fails, try geocoding").
  - **Performance:** Faster inference times compared to running local models on consumer hardware.
  
### Integration Plan (Next Steps):
1. **Dependency:** Install `langchain-google-genai`.
2. **Configuration:** Acquire Google AI Studio API Key.
3. **Code Update:** Modify `backend/brain/workflow.py` to add the Google provider switch (logic is already compatible).

## 3. System Status
- **Backend:** Functional (Python/Flask).
- **Frontend:** Improved "CityGPT" layout.
- **Agent Workflow:** Ready for Gemini integration to boost intelligence.
