"""Run or dry-run Personal Advisory Board behavioral evals with progressive skill loading."""

import argparse
import json
import os
from pathlib import Path
import urllib.error
import urllib.request


PACKAGE_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_EVALS = PACKAGE_ROOT / "evals" / "evals.json"


def load_system_prompt(skill_names, include_frameworks=False):
    parts = [
        (PACKAGE_ROOT / "PROJECT_INSTRUCTIONS.md").read_text(encoding="utf-8").strip(),
    ]
    ordered_skills = ["human-conversation"]
    for name in skill_names:
        if name not in ordered_skills:
            ordered_skills.append(name)

    for skill in ordered_skills:
        skill_path = PACKAGE_ROOT / "skills" / skill / "SKILL.md"
        if not skill_path.is_file():
            raise FileNotFoundError(f"Missing skill file: {skill_path}")
        parts.append(f"## Loaded Skill: {skill}\n\n{skill_path.read_text(encoding='utf-8').strip()}")

    if include_frameworks:
        fw_path = PACKAGE_ROOT / "knowledge" / "FRAMEWORKS.md"
        parts.append(fw_path.read_text(encoding="utf-8").strip())

    return "\n\n---\n\n".join(parts), ordered_skills


def post_json(url, payload, headers):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from {url}: {body}") from exc


def call_provider(provider, model, system_prompt, user_prompt):
    if provider == "openai":
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError("OPENAI_API_KEY is not set.")
        data = post_json(
            "https://api.openai.com/v1/chat/completions",
            {
                "model": model or "gpt-4.1-mini",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.3,
            },
            {"Authorization": f"Bearer {api_key}"},
        )
        return data["choices"][0]["message"]["content"]

    if provider == "anthropic":
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise EnvironmentError("ANTHROPIC_API_KEY is not set.")
        data = post_json(
            "https://api.anthropic.com/v1/messages",
            {
                "model": model or "claude-sonnet-4-20250514",
                "max_tokens": 1200,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}],
            },
            {"x-api-key": api_key, "anthropic-version": "2023-06-01"},
        )
        return "".join(block["text"] for block in data["content"] if block.get("type") == "text")

    if provider == "gemini":
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise EnvironmentError("GEMINI_API_KEY is not set.")
        chosen_model = model or "gemini-2.5-flash"
        data = post_json(
            f"https://generativelanguage.googleapis.com/v1beta/models/{chosen_model}:generateContent?key={api_key}",
            {
                "system_instruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            },
            {},
        )
        candidates = data.get("candidates", [])
        if not candidates:
            raise RuntimeError(f"Empty Gemini response: {data}")
        return "".join(p.get("text", "") for p in candidates[0]["content"]["parts"])

    raise ValueError(f"Unsupported provider: {provider}")


def judge_response(provider, model, case, response_text):
    judge_system = (
        "You are a strict evaluator for an Algerian Darija Personal Advisory Board assistant. "
        "Return ONLY valid JSON with keys: pass (boolean), score (integer 1-5), notes (short string)."
    )
    judge_prompt = (
        f"User prompt:\n{case['prompt']}\n\n"
        f"Expected criteria:\n{case['expected']}\n\n"
        f"Assistant response:\n{response_text}"
    )
    raw = call_provider(provider, model, judge_system, judge_prompt).strip()
    if raw.startswith("```"):
        raw = raw.strip("`").removeprefix("json").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"pass": None, "score": None, "notes": raw}


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evals", type=Path, default=DEFAULT_EVALS)
    parser.add_argument("--id", help="Run only one eval id")
    parser.add_argument("--category", help="Filter evals by category")
    parser.add_argument("--include-frameworks", action="store_true", help="Include knowledge/FRAMEWORKS.md")
    parser.add_argument("--provider", choices=("openai", "anthropic", "gemini"))
    parser.add_argument("--model", help="Override default provider model")
    parser.add_argument("--judge", action="store_true", help="Score responses with the selected provider")
    parser.add_argument("--dry-run", action="store_true", help="Assemble prompts and report sizes without API calls")
    parser.add_argument("--out", type=Path, help="Optional JSON output path")
    return parser.parse_args()


def main():
    args = arguments()
    payload = json.loads(args.evals.read_text(encoding="utf-8"))
    cases = payload["tests"]
    if args.id:
        cases = [c for c in cases if c["id"] == args.id]
    if args.category:
        cases = [c for c in cases if c.get("category") == args.category]
    if not cases:
        raise SystemExit("No matching eval cases found.")

    dry_run = args.dry_run or not args.provider
    results = []
    for case in cases:
        system_prompt, loaded_skills = load_system_prompt(
            case.get("skills", []), include_frameworks=args.include_frameworks
        )
        entry = {
            "id": case["id"],
            "category": case.get("category", "general"),
            "loaded_skills": loaded_skills,
            "system_chars": len(system_prompt),
            "approx_tokens": round(len(system_prompt) / 4),
        }
        if not dry_run:
            reply = call_provider(args.provider, args.model, system_prompt, case["prompt"])
            entry["response"] = reply
            if args.judge:
                entry["judgment"] = judge_response(args.provider, args.model, case, reply)
        results.append(entry)

    output = {
        "mode": "dry-run" if dry_run else args.provider,
        "count": len(results),
        "results": results,
    }
    text = json.dumps(output, ensure_ascii=False, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, EnvironmentError, RuntimeError) as exc:
        raise SystemExit(str(exc)) from exc
