# AI Tools for Algorithm Understanding (Free & Good Reasoning)

## Recommended Tools (No/Low Credits Required)

### 1. **Google AI Studio (Gemini)** ⭐ BEST FOR YOU
- **URL:** https://aistudio.google.com/
- **Model:** Gemini 2.0 Flash (Free tier)
- **Credits:** Generous free quota (60 requests/minute)
- **Reasoning:** Excellent for code analysis and algorithm explanation
- **Why Good:** 
  - Can analyze your entire codebase
  - Good at mathematical explanations
  - Built-in code execution
  - Long context window (1M tokens)
- **Perfect For:** Understanding complex algorithms, debugging logic

### 2. **Perplexity AI** ⭐ FOR RESEARCH
- **URL:** https://www.perplexity.ai/
- **Model:** Multiple (Claude, GPT-4, etc.) on free tier
- **Credits:** 5 free "Pro" searches per day
- **Reasoning:** Great for researching VRPTW literature
- **Why Good:**
  - Cites academic papers
  - Can search latest research
  - Good for understanding context
- **Perfect For:** Learning about existing VRPTW algorithms, academic research

### 3. **HuggingChat** ⭐ COMPLETELY FREE
- **URL:** https://huggingface.co/chat/
- **Model:** Llama 3.1 70B, Mixtral, etc.
- **Credits:** Unlimited free usage
- **Reasoning:** Good reasoning, no restrictions
- **Why Good:**
  - No signup required
  - Multiple model choices
  - Good for code review
- **Perfect For:** Daily code questions, algorithm walkthroughs

### 4. **Claude.ai (Free Tier)** ⭐ FOR DEEP ANALYSIS
- **URL:** https://claude.ai/
- **Model:** Claude 3.5 Sonnet
- **Credits:** Limited free messages (~30-50/day)
- **Reasoning:** **Excellent** reasoning capabilities
- **Why Good:**
  - Best for complex logical reasoning
  - Great at breaking down algorithms
  - Can handle long documents
- **Perfect For:** Deep algorithm analysis, optimization suggestions

### 5. **Ollama (Local)** ⭐ UNLIMITED & PRIVATE
- **URL:** https://ollama.ai/
- **Model:** Llama 3.1, Mixtral, Qwen, DeepSeek-Coder
- **Credits:** None (runs on your PC)
- **Reasoning:** Good reasoning for local models
- **Why Good:**
  - Completely free and unlimited
  - 100% private (offline)
  - Fast on good hardware
  - No internet needed
- **Setup:**
  ```bash
  # Install Ollama
  # Then run:
  ollama run llama3.1:70b
  # Or for coding:
  ollama run deepseek-coder:33b
  ```
- **Perfect For:** Unlimited experimentation, learning, private code review

### 6. **ChatGPT (Free Tier)**
- **URL:** https://chat.openai.com/
- **Model:** GPT-4o-mini (Free)
- **Credits:** Limited free usage
- **Reasoning:** Decent, but not as deep as Claude
- **Why Good:**
  - Fast responses
  - Good for quick questions
- **Perfect For:** Quick algorithm questions

---

## Usage Recommendations

### For Understanding Your Algorithm:
**Best Approach:** Use **Google AI Studio** or **Ollama + Llama 3.1 70B**

**Why:**
- Can paste entire files
- Good at mathematical reasoning
- Can trace through code step-by-step

**Example Prompt:**
```
I have a VRPTW solver using Modified Insertion Heuristic.
Here's my code: [paste mih.py]

Can you explain:
1. How the regret calculation works (line 59-64)?
2. Why we use 0.3*early + 0.7*late for sorting?
3. What happens if all positions are infeasible?
```

### For Learning VRPTW Theory:
**Best Approach:** Use **Perplexity AI**

**Example Search:**
```
"VRPTW state-of-the-art algorithms 2023-2024 
benchmark results Solomon instances"
```

### For Daily Coding Help:
**Best Approach:** **HuggingChat** (unlimited) or **Claude** (if you have credits left)

---

## Advanced: Setting Up Ollama for Deep Work

### Installation
```bash
# Windows
winget install Ollama.Ollama

# Or download from ollama.ai
```

### Recommended Models for Algorithm Understanding

1. **DeepSeek Coder 33B** (Best for code)
   ```bash
   ollama run deepseek-coder:33b-instruct
   ```

2. **Llama 3.1 70B** (Best for reasoning)
   ```bash
   ollama run llama3.1:70b
   ```

3. **Qwen 2.5 Coder 32B** (Fast + Good)
   ```bash
   ollama run qwen2.5-coder:32b
   ```

### Example Session
```bash
ollama run llama3.1:70b

>>> I have a Python function that implements regret-based 
    insertion. Can you trace through this logic?
    
    [paste code]

>>> What would happen if I changed the regret formula to 
    use the third-best instead of second-best?
```

---

## Tool Comparison Matrix

| Tool | Free Quota | Reasoning | Code Analysis | Math | Setup |
|------|-----------|-----------|---------------|------|-------|
| **Gemini Studio** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | Easy |
| **Perplexity** | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | Easy |
| **HuggingChat** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | Easy |
| **Claude** | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Easy |
| **Ollama** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | Medium |
| **ChatGPT Free** | ⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | Easy |

---

## My Top Recommendation for You

**Primary:** **Google AI Studio (Gemini 2.0 Flash)**
- Best balance of free quota, reasoning, and code analysis
- Can handle your entire MAVROS codebase
- Good at math explanations

**Backup:** **Ollama with Llama 3.1 70B**
- For unlimited deep-dive sessions
- When you want to experiment without limits
- Requires decent hardware (16GB+ RAM recommended)

**For Research:** **Perplexity**
- When you need to find academic papers
- Understanding what OR-Tools does differently
- Comparing your approach to state-of-the-art

---

## Pro Tips

1. **Use Multiple Tools:** Each has strengths
   - Gemini for code tracing
   - Claude for deep reasoning
   - Perplexity for research
   
2. **Be Specific:** Instead of "explain this algorithm", ask:
   - "What is the time complexity of this loop?"
   - "Why does this produce a better solution than greedy?"
   - "Can you trace through this with input [1,2,3]?"

3. **Upload Full Context:** Most tools now accept file uploads
   - Upload your entire `mih.py`
   - Upload `data_structures.py` for context
   - Upload a sample input file

4. **Iterate:** Start broad, then drill down
   - First: "Explain the overall MIH approach"
   - Then: "Now explain the regret calculation"
   - Finally: "Why does regret work better than greedy?"
