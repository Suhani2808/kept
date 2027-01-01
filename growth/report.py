"""Client report. If an LLM writes it, every number must already exist in the facts."""
import re

from . import llm


def numbers(text):
    return {n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,]*\.?\d*", text)}


def grounded(text, facts):
    return numbers(text) <= numbers(facts)


def write(k, alerts, rec):
    best, worst = k.roas.idxmax(), k.roas.idxmin()
    lines = [f"{best} has the best return at {k.roas[best]:.2f}x; {worst} is lowest at {k.roas[worst]:.2f}x."]
    if alerts:
        a = alerts[-1]
        lines.append(f"{len(alerts)} days earned far less than expected. Most recent: {a['channel']} on {a['date']}. Check tracking and checkout first.")
    moves = sorted(rec["recommended"], key=lambda c: rec["recommended"][c] - rec["current"][c])
    d = lambda c: abs(rec["recommended"][c] - rec["current"][c])  # noqa: E731
    lines.append(f"Test moving budget from {moves[0]} (down Rs {d(moves[0]):.0f} a day) to {moves[-1]} (up Rs {d(moves[-1]):.0f} a day). "
                 f"The model estimates {rec['predicted_lift']:.1%} more revenue for the same spend.")
    facts = "\n".join(lines)
    text = llm.complete("Rewrite as a clear client update, at most 100 words. Use only these facts and copy numbers exactly.", facts)
    return text if text and grounded(text, facts) else facts
