"""Translation service: Chinese → Vietnamese.

Supports three backends:
1. DeepSeek: DeepSeek API (OpenAI-compatible, cheap & good)
2. GPT: OpenAI API
3. Local: Helsinki-NLP/opus-mt-zh-vi via ctranslate2 (no API key needed)
"""
from pathlib import Path
from config import settings

_local_model = None
_tokenizer = None


def _get_local_model():
    """Lazy-load local translation model."""
    global _local_model, _tokenizer
    if _local_model is not None:
        return _local_model, _tokenizer

    import ctranslate2
    from transformers import AutoTokenizer

    model_dir = Path(settings.model_dir) / "opus-mt-zh-vi-ct2"
    if not model_dir.exists():
        raise FileNotFoundError(
            f"Local model not found at {model_dir}. "
            "Run: python scripts/download_translation_model.py"
        )

    _local_model = ctranslate2.Translator(str(model_dir), device="cpu")
    _tokenizer = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-zh-vi")
    return _local_model, _tokenizer


def translate_batch(
    texts: list[str],
    source_lang: str = "zh",
    target_lang: str = "vi",
) -> list[str]:
    """Translate a batch of texts from Chinese to Vietnamese."""
    if not texts:
        return []

    provider = settings.translation_provider

    if provider in ("gpt", "deepseek") and settings.openai_api_key:
        model = "deepseek-chat" if provider == "deepseek" else "gpt-4o-mini"
        return _translate_openai_compatible(texts, model, target_lang)
    else:
        return _translate_local(texts)


def _translate_local(texts: list[str]) -> list[str]:
    """Translate using local opus-mt-zh-vi model (no API key needed)."""
    model, tokenizer = _get_local_model()

    results = []
    # Process in batches of 8
    batch_size = 8
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]

        # Tokenize
        inputs = tokenizer(batch, padding=True, truncation=True, max_length=512, return_tensors="np")
        source_tokens = [tokenizer.convert_ids_to_tokens(ids) for ids in inputs["input_ids"]]

        # Translate
        target_prefix = [["</s>"]] * len(batch)
        translations = model.translate_batch(
            source_tokens,
            target_prefix=target_prefix,
            beam_size=4,
            max_decoding_length=256,
        )

        # Detokenize
        for trans in translations:
            token_ids = tokenizer.convert_tokens_to_ids(trans.hypotheses[0])
            text = tokenizer.decode(token_ids, skip_special_tokens=True)
            results.append(text.strip())

    return results


def _translate_openai_compatible(texts: list[str], model: str = "deepseek-chat", target_lang: str = "vi") -> list[str]:
    """Translate using OpenAI-compatible API (DeepSeek, GPT, etc.)."""
    from openai import OpenAI

    client = OpenAI(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url or None,
    )

    prompts = {
        "vi": "You are a professional Chinese-to-Vietnamese translator. Translate to natural, colloquial Vietnamese. Output numbered lines only.",
        "en": "You are a professional Chinese-to-English translator. Translate to natural, conversational English. Output numbered lines only.",
    }
    system_prompt = prompts.get(target_lang, prompts["vi"])

    numbered = "\n".join(f"{i+1}. {t}" for i, t in enumerate(texts))

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": numbered},
        ],
        temperature=0.5,
    )

    result = response.choices[0].message.content.strip()

    translated = []
    for line in result.split("\n"):
        line = line.strip()
        if not line:
            continue
        if line[0].isdigit():
            dot_idx = line.find(".")
            paren_idx = line.find(")")
            sep_pos = min(
                dot_idx if dot_idx > 0 else len(line),
                paren_idx if paren_idx > 0 else len(line),
            )
            if sep_pos < len(line):
                line = line[sep_pos + 1:].strip()
        translated.append(line)

    while len(translated) < len(texts):
        translated.append("")

    return translated[:len(texts)]
