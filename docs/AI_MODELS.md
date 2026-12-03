# AI Model Policy and Verification Register

## Policy

Model names in early planning documents are hypotheses, not confirmed dependencies. No model is approved until its exact identity and terms are verified.

For every candidate, record:

- Exact provider and model identifier
- Official model/provider page
- Availability on the intended platform
- API or local runtime availability
- Licence and permitted use
- Free-tier terms, quota and rate limits
- Data retention and privacy terms
- Hardware and memory requirements
- Context/image/audio capabilities
- Benchmark score, latency and peak memory
- Decision and verification date

## Role priorities (historical blueprint; all unverified)

| Role | TRY-1 | TRY-2 | TRY-3 |
|---|---|---|---|
| Fast answers + photo | Gemini 3.6 Flash | Groq Llama 3.3 70B | Qwen3.5-4B local |
| Hard reasoning | DeepSeek V4 Pro (NIM) | Nemotron 3 Ultra | Gemini Flash |
| Question generation + verification | DeepSeek V4 Pro + Nemotron 3 Ultra | Qwen3.5 | Gemini Flash |
| Deep research | Gemini 3.6 Flash + search | DeepSeek V4 Pro | Nemotron 3 Ultra |
| Coding | Kimi K2.6 (NIM) | DeepSeek V4 Pro | Nemotron 3 Ultra |
| Offline tutor | Qwen3.5-9B | Qwen3.5-4B | Qwen3.5-2B |
| OCR | PaddleOCR-VL-1.5 | Falcon OCR 270M | Gemini Flash |
| Embeddings | Harrier-OSS-v1-0.6b | Harrier 270M | Qwen3-Embedding 0.6B |
| Reranker | jina-reranker-v3.5 | bge-reranker-v2-m3 | gte-multilingual-reranker-base |
| Hinglish voice | Trelis whisper-hinglish-preview | Vaani-2 Flash | Gemini audio, then Whisper Small |
| Router | Qwen3.5-2B | Qwen3.5-0.8B | Existing Qwen2.5-1.5B |

**Important:** These exact names and variants require current verification. Do not silently substitute alternatives.

## Benchmark policy

The planned benchmark uses the same fixed authentic JEE PYQ sheet for all relevant solvers. Record Main and Advanced results separately.

Historical target thresholds:
- LLM quality: at least 12/20, with 10 Main and 10 Advanced questions
- Router classification: at least 17/20
- Retrieval top-3: at least 7/10
- OCR: at least 4/5
- Router latency: under 5 seconds
- Offline tutor: at least 3 tokens/second
- Reject configurations that exceed the project's memory limit or make the machine unstable

These are proposed acceptance targets, not achieved results.

## Zero-cost requirement

Do not enter payment details, activate paid trials or use billable endpoints without explicit approval. Confirm that a free tier is genuinely usable for the intended personal workload.
