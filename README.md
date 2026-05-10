# The Pitch Visualizer: From Words to Storyboard 🎬

A modern, fast, and intelligent web application that translates a written narrative into a multi-panel visual storyboard using AI. 

## 🌟 Features
- **Intelligent Segmentation**: Uses `nltk` to logically split a text block into coherent narrative scenes.
- **LLM Prompt Engineering**: Employs OpenAI's GPT models to transform basic narrative sentences into highly descriptive, visually rich text-to-image prompts.
- **Image Generation**: Integrates with OpenAI's DALL-E 3 for high-quality storyboard visualizations.
- **Dynamic UX**: A dark-mode, glassmorphism UI built with Vanilla JS that streams the storyboard generation sequentially so users see immediate progress.

## 🚀 Setup Instructions

### 1. Prerequisites
- Python 3.9+
- An OpenAI API Key

### 2. Installation
Clone the repository, navigate into it, and install dependencies:
```bash
git clone <your-repo-url>
cd PitchVisualizer
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root directory (you can rename `.env.example` to `.env`) and add your OpenAI API Key:
```env
OPENAI_API_KEY=sk-proj-...
```

### 4. Running the Service
Start the FastAPI server:
```bash
python -m uvicorn main:app --reload
```
The server will start on `http://127.0.0.1:8000`.

### 5. Usage
- Open `http://127.0.0.1:8000` in your browser.
- Paste a multi-sentence narrative in the text box.
- (Optional) Choose a visual style like "Cinematic" or "Cyberpunk".
- Click **Generate Storyboard** and watch the magic happen!

## 🧠 Design Choices & Prompt Engineering Methodology

### Separation of Concerns
The backend strictly splits NLP tasks (`utils/nlp.py`) and AI generation (`utils/ai_services.py`). The frontend controls the loop, sequentially requesting panels so that API rate limits aren't overwhelmed, while keeping the user informed of progress.

### Prompt Engineering
A common issue in direct Sentence-to-Image translation is that narrative sentences lack visual context (e.g., "Then he went to the store."). 

To solve this, a *Secondary LLM* (`gpt-3.5-turbo`) is used as a Prompt Engineer. We provide it with a system prompt:
> *"You are an expert prompt engineer for AI image generators... transform it into a highly detailed, artistic, and visually imaginative text-to-image prompt. Describe the lighting, atmosphere, subject matter prominently, and color palette."*

We dynamically append the user-selected **style** (like "Cyberpunk") directly into the system instruction, ensuring the LLM explicitly mandates that aesthetic. The resulting output is a visual master-prompt (typically 30-50 words) that guarantees high structural and artistic fidelity when passed to the DALL-E 3 engine.
