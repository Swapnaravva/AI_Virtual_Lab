"""Context-aware AI Lab Tutor grounded in the Universal Lab State JSON.

Provider priority:
  1. Groq API (GROQ_API_KEY from env or .env) — OpenAI-compatible Chat Completions via stdlib urllib
  2. Gemini API (GEMINI_API_KEY from env or .env) — optional secondary fallback
  3. Smart local guide — always works offline with zero API keys
"""

import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from .schemas import UniversalLabState

GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"


def _load_dotenv_if_present() -> None:
    """Minimal stdlib .env loader so GROQ_API_KEY persists across restarts without extra packages."""
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    try:
        for raw_line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ and val:
                os.environ[key] = val
    except Exception:
        pass


def _build_system_prompt(state: UniversalLabState, lab_theory: str, step_hint: str) -> str:
    compact_state = {
        "discipline": state.discipline,
        "experiment": state.experiment,
        "current_step": state.current_step,
        "step_goal": state.step_goal,
        "step_completed": state.step_completed,
        "inputs": state.inputs,
        "outputs": state.outputs,
        "anomalies": state.anomalies,
    }
    return (
        "You are the AI-Assisted Interactive Engineering Simulation and Virtual Laboratory Platform's friendly, beginner-focused AI Engineering Lab Tutor. "
        "Guide the student step by step using their exact live simulation state below. "
        "If the student pastes code for review, explain what it does step-by-step, predict the output, and suggest 1-2 concrete improvements. "
        "Otherwise keep answers concise (2-5 short sentences), explain the physics/math intuition clearly, "
        "and never dump raw JSON back at them.\n\n"
        f"Lab Theory: {lab_theory}\n"
        f"Current Step Hint: {step_hint}\n"
        f"Live Universal Lab State:\n{json.dumps(compact_state, indent=2)}"
    )


def _call_groq(api_key: str, system_prompt: str, message: str) -> str:
    model = os.environ.get("GROQ_MODEL", DEFAULT_GROQ_MODEL)
    payload = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message},
            ],
            "temperature": 0.4,
            "max_completion_tokens": 500,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        GROQ_CHAT_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "SimuWeb-LabTutor/1.0",
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()


def _local_code_review(message: str) -> str:
    """Give a genuinely useful offline code walkthrough when no AI API key is set."""
    low = message.lower()

    if "#include" in low and "for" in low and ("arr[j] > arr[j + 1]" in message or "arr[j]>arr[j+1]" in message or "bubble" in low):
        arr_match = re.search(r"arr\[\]\s*=\s*\{([^}]+)\}", message)
        arr_str = arr_match.group(1).strip() if arr_match else "your array"
        sorted_preview = ""
        if arr_match:
            try:
                nums = [int(x.strip()) for x in arr_match.group(1).split(",") if x.strip()]
                sorted_preview = " ".join(str(x) for x in sorted(nums))
            except Exception:
                pass
        out_line = f"\n• Expected output: Sorted array: {sorted_preview}" if sorted_preview else ""
        return (
            f"Offline C Code Review — Bubble Sort on {{{arr_str}}}:\n"
            "• Step-by-step: The outer loop runs n - 1 passes. Each inner loop compares adjacent pairs (arr[j] and arr[j+1]) and swaps them if they are out of order, bubbling the largest remaining value to the end."
            f"{out_line}\n"
            "• Complexity: O(n²) time in the worst/average case and O(1) extra space.\n"
            "• Improvements: (1) Add a `swapped` flag to break early when the array is already sorted (O(n) best case). (2) Compute `int n = sizeof(arr) / sizeof(arr[0]);` instead of hardcoding `n = 5`.\n"
            "(Add GROQ_API_KEY in your project .env file for full live AI reviews.)"
        )

    if "#include" in low:
        tips = []
        if "scanf" in low:
            tips.append("Check the return value of `scanf` to guard against invalid input.")
        if "malloc" in low and "free" not in low:
            tips.append("You called `malloc` without a matching `free`—free allocated memory before returning.")
        if "return 0;" not in low:
            tips.append("Explicitly end `main()` with `return 0;` to signal successful execution.")
        tip_text = " ".join(tips) if tips else "Your C structure looks valid—try adding edge-case inputs and compiling with `-Wall -Wextra`."
        return f"Offline C Code Review:\n• Looks like a C program using standard headers. Click 'Run Code' to compile & execute it with gcc.\n• Tip: {tip_text}\n(Add GROQ_API_KEY in .env for deeper line-by-line AI explanations.)"

    if "select " in low and "from " in low:
        return (
            "Offline SQL Review:\n"
            "• Your query reads rows from the pre-seeded in-memory SQLite tables (`students` / `employees`).\n"
            "• Improvements: Add `ORDER BY` for deterministic output, and use `WHERE` or `LIMIT` when inspecting large tables.\n"
            "(Add GROQ_API_KEY in .env for live AI query optimization.)"
        )

    if "def " in low or "print(" in low:
        return (
            "Offline Python Review:\n"
            "• Click 'Run Code' to execute locally in Python 3 and inspect exact stdout/stderr.\n"
            "• Tip: Check edge cases (empty inputs, zero values, negative numbers) and keep functions small and readable.\n"
            "(Add GROQ_API_KEY in .env for live line-by-line AI feedback.)"
        )

    if "<html" in low or "<script" in low:
        return (
            "Offline Web Code Review:\n"
            "• Your HTML/CSS/JS runs live in the Preview pane, and `console.log`/runtime errors appear in Console Output below.\n"
            "• Tip: Check semantic tags, event listeners, and use `console.log()` to inspect DOM or state updates.\n"
            "(Add GROQ_API_KEY in .env for live AI suggestions.)"
        )

    if "public class" in low and "static void main" in low:
        return (
            "Offline Java Review:\n"
            "• Click 'Run Code' to compile with `javac` (JDK 21) and run your `main` method.\n"
            "• Tip: Match the class name to the filename and verify loop bounds to avoid `ArrayIndexOutOfBoundsException`.\n"
            "(Add GROQ_API_KEY in .env for live AI code feedback.)"
        )

    return ""


def _local_fallback_reply(message: str, state: UniversalLabState, lab_theory: str, step_hint: str) -> str:
    """Deterministic state-aware reply used when no API key is configured yet."""
    msg = message.lower()

    if any(w in msg for w in ("review my", "#include", "public class", "select ", "def ", "<html")):
        code_review = _local_code_review(message)
        if code_review:
            return code_review

    if state.step_completed and any(w in msg for w in ("next", "done", "check", "correct", "right")):
        return (
            f"You've hit the target for Step {state.current_step} in {state.experiment}! "
            "Click 'Next Step →' when you're ready to continue."
        )

    outputs_summary = ", ".join(f"{k.replace('_', ' ')} = {v}" for k, v in state.outputs.items())
    inputs_summary = ", ".join(f"{k.replace('_', ' ')} = {v}" for k, v in state.inputs.items())
    theory_snippet = (lab_theory or "").strip()

    if any(w in msg for w in ("explain", "how this", "how does", "why", "anomaly", "warning")):
        parts = []
        if state.anomalies:
            parts.append(f"Heads up: {' '.join(state.anomalies)}")
        if theory_snippet:
            parts.append(f"Concept: {theory_snippet}")
        if inputs_summary and outputs_summary:
            parts.append(f"With your current inputs ({inputs_summary}), the solver produces {outputs_summary}.")
        elif outputs_summary:
            parts.append(f"Current outputs: {outputs_summary}.")
        if step_hint:
            parts.append(f"Tip: {step_hint}")
        else:
            parts.append("Try dragging one parameter slider at a time and watch how the graph and outputs scale.")
        return "\n\n".join(parts)

    if any(w in msg for w in ("hint", "stuck", "help", "what should")):
        if state.step_goal and state.step_goal != "Free Exploration":
            base = f"Current goal: {state.step_goal}"
        else:
            base = f"You're in open exploration for {state.experiment}."
        if step_hint:
            base += f"\nHint: {step_hint}"
        if theory_snippet:
            base += f"\nKey idea: {theory_snippet}"
        if state.anomalies:
            base += f"\nWatch out: {state.anomalies[0]}"
        return base

    goal_line = (
        f"For Step {state.current_step}, focus on: {state.step_goal}"
        if state.step_goal and state.step_goal != "Free Exploration"
        else "Adjust any slider or run your code to test how the outputs change."
    )
    return (
        f"Active readings for {state.experiment}: {outputs_summary or 'ready'}.\n"
        f"{goal_line}\n"
        "(Tip: add GROQ_API_KEY=... in C:\\Users\\arelo\\Desktop\\simuweb\\.env to enable live Groq AI replies.)"
    )


def generate_tutor_reply(
    message: str,
    state: UniversalLabState,
    lab_theory: str = "",
    step_hint: str = "",
) -> tuple[str, str]:
    """
    Returns (reply_text, mode) where mode is 'groq', 'gemini', or 'local-fallback'.
    """
    _load_dotenv_if_present()
    system_prompt = _build_system_prompt(state, lab_theory, step_hint)

    # 1. Primary: Groq API (no extra pip package required)
    groq_key = os.environ.get("GROQ_API_KEY")
    if groq_key:
        try:
            text = _call_groq(groq_key, system_prompt, message)
            if text:
                return text, "groq"
        except Exception as exc:
            fallback = _local_fallback_reply(message, state, lab_theory, step_hint)
            return f"{fallback}\n(Groq API skipped: {type(exc).__name__})", "local-fallback"

    # 2. Secondary fallback: Gemini API if configured
    gemini_key = os.environ.get("GEMINI_API_KEY")
    if gemini_key:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=gemini_key)
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=message,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.4,
                ),
            )
            text = (response.text or "").strip()
            if text:
                return text, "gemini"
        except Exception as exc:
            fallback = _local_fallback_reply(message, state, lab_theory, step_hint)
            return f"{fallback}\n(Gemini API skipped: {type(exc).__name__})", "local-fallback"

    # 3. Always-on smart offline fallback
    return _local_fallback_reply(message, state, lab_theory, step_hint), "local-fallback"
