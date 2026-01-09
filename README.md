# 🏥 Clinical Summarizer

An AI-powered tool to extract clinical information from doctor-patient consultation transcripts and generate structured summaries.

## Features

- **Multi-format Input**: Paste text or upload `.txt`/`.pdf` files
- **Structured Extraction**: Symptoms, family history, social history, risk factors, recommended tests
- **Clinical Summary**: AI-generated concise summary
- **Export Options**: Download as JSON or formatted text report
- **Configurable LLM**: Works with OpenAI (GPT-4o) or DeepSeek

## Architecture

```
┌─────────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Streamlit UI   │────▶│   Extractor  │────▶│  LLM (GPT-4o/   │
│  (app.py)       │     │  (extractor  │     │   DeepSeek)     │
│                 │◀────│    .py)      │◀────│                 │
└─────────────────┘     └──────────────┘     └─────────────────┘
        │
        ▼
┌─────────────────┐
│   PDF Utils     │
│  (pdf_utils.py) │
└─────────────────┘
```

## Technical Approach

### NLP Technique
- **Method**: LLM-based structured extraction with GPT-4o/DeepSeek
- **Why**: Medical dialogues contain implicit information that rule-based NER misses. LLMs understand context like "it goes away when I stop" = relieving factor.

### Handling Ambiguity
1. **Explicit tagging**: Only extract explicitly stated or clearly implied info
2. **Default values**: "Not mentioned" for missing fields instead of guessing
3. **Low temperature**: 0.1 temperature for consistent, factual outputs
4. **User review**: UI displays extracted data for human verification

### Evaluation Metrics
| Aspect | Metric | Method |
|--------|--------|--------|
| Extraction | Precision, Recall, F1 | Compare against annotated gold standard |
| Summarization | ROUGE-L, BERTScore | Against reference summaries |
| Faithfulness | Factual consistency | Verify no hallucinated facts |
| Clinical utility | Expert rating (1-5) | Domain expert review |
