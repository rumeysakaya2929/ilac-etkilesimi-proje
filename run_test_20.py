import os
import time
import json
import sys
from difflib import SequenceMatcher
import pandas as pd
from dotenv import load_dotenv
import google.generativeai as genai


def parse_keys(env_value: str):
    if not env_value:
        return []
    env_value = env_value.strip()
    # Try JSON array
    try:
        if env_value.startswith('['):
            return [k.strip().strip('"\'"') for k in json.loads(env_value)]
    except Exception:
        pass
    # Comma separated
    return [k.strip().strip('"\'"') for k in env_value.split(',') if k.strip()]


def is_quota_error(e: Exception) -> bool:
    msg = str(e).lower()
    return 'quota exceeded' in msg or 'resource_exhausted' in msg or 'generate_content_free_tier_requests' in msg


def configure_model_with_key(key: str):
    genai.configure(api_key=key)
    return genai.GenerativeModel('gemini-2.5-flash-lite')


def short_similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def main():
    # Ensure stdout uses utf-8 to avoid encoding errors when printing Unicode
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

    # Try loading .env from repo root and from the ilac-etkilesim-api subfolder
    here = os.path.dirname(__file__)
    load_dotenv(os.path.join(here, '.env'))
    load_dotenv(os.path.join(here, 'ilac-etkilesim-api', '.env'))
    # Try several environment variable names for keys
    raw = os.getenv('GEMINI_API_KEYS') or os.getenv('GEMINI_API_KEY') or os.getenv('API_KEYS')
    keys = parse_keys(raw)

    if not keys:
        print('WARNING: No API keys found in GEMINI_API_KEYS, GEMINI_API_KEY or API_KEYS. Aborting.')
        sys.exit(1)

    # load dataset
    csv_path = os.path.join(os.path.dirname(__file__), 'ilac-etkilesim-api', 'veri_seti_temiz.csv')
    if not os.path.exists(csv_path):
        csv_path = os.path.join(os.path.dirname(__file__), 'veri_seti_temiz.csv')
    if not os.path.exists(csv_path):
        print(f'❌ Dataset not found at {csv_path}')
        sys.exit(1)

    df = pd.read_csv(csv_path)
    total = min(20, len(df))

    results = []
    key_index = 0
    model = configure_model_with_key(keys[key_index])
    print(f'Using API key index {key_index} (len={len(keys[key_index])})')

    for i in range(total):
        row = df.iloc[i]
        d1 = str(row['birinci_ilac']).strip()
        d2 = str(row['ikinci_ilac']).strip()
        expected = str(row['etkilesim_detayi']).strip()

        prompt = f"İki ilaç: {d1} ve {d2}. Bu kombinasyon için kısa (tek cümle) bir etkileşim açıklaması yazın."

        attempt = 0
        max_attempts = len(keys)
        resp_text = ''
        while attempt < max_attempts:
            try:
                gen = model.generate_content(prompt)
                resp_text = gen.text.strip()
                break
            except Exception as e:
                print(f'Model call failed (key index {key_index}): {e}')
                if is_quota_error(e) and key_index + 1 < len(keys):
                    key_index += 1
                    print(f'Rotating to key index {key_index}')
                    model = configure_model_with_key(keys[key_index])
                    attempt += 1
                    time.sleep(1)
                    continue
                else:
                    print('Unrecoverable model error; stopping test run.')
                    break

        if not resp_text:
            results.append({'birinci_ilac': d1, 'ikinci_ilac': d2, 'expected': expected, 'response': '', 'similarity': 0.0, 'correct': False})
            continue

        sim = short_similarity(expected, resp_text)
        contains = expected.lower() in resp_text.lower()
        correct = contains or sim >= 0.6

        results.append({'birinci_ilac': d1, 'ikinci_ilac': d2, 'expected': expected, 'response': resp_text, 'similarity': sim, 'correct': correct})
        print(f'[{i+1}/{total}] {d1} + {d2} -> sim={sim:.2f} correct={correct}')

    # Ensure results are written even if some calls failed
    res_df = pd.DataFrame(results)
    out_path = os.path.join(os.path.dirname(__file__), 'test_sonuclari_20.csv')
    res_df.to_csv(out_path, index=False)

    correct_count = res_df['correct'].sum()
    accuracy = correct_count / len(res_df) if len(res_df) > 0 else 0.0
    print(f'Test complete. Accuracy: {accuracy*100:.2f}% ({correct_count}/{len(res_df)})')


if __name__ == '__main__':
    main()
