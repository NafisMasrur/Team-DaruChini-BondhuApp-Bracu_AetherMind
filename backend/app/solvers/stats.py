"""Chapter 17: statistics (mean, median, mode), raw data and grouped frequency tables."""
import re
from statistics import multimode

from .base import Result, Solver, Step, bn, has, register
from ..textutil import to_ascii_digits


def _rec_stats(text: str):
    if not has(text, "mean", "median", "mode", "গড়", "গড়", "মধ্যক", "প্রচুরক", "average", "gor", "moddhok", "prochurok"):
        return None
    t = to_ascii_digits(text)
    want = [w for w, keys in (("mean", ("mean", "গড়", "গড়", "average", "gor")), ("median", ("median", "মধ্যক", "moddhok")),
                              ("mode", ("mode", "প্রচুরক", "prochurok"))) if has(text, *keys)]
    classes = re.findall(r"(\d+)\s*-\s*(\d+)", t)
    toks = re.findall(r"\d+\s*-\s*\d+|\d+", t)
    if len(classes) >= 3 and len(toks) == 2 * len(classes) and all(("-" in a) and ("-" not in b) for a, b in zip(toks[::2], toks[1::2])):
        return {"classes": [[int(a), int(b)] for a, b in classes], "frequencies": [int(f) for f in toks[1::2]], "want": want}
    if len(classes) >= 3:
        after = t[t.rfind(classes[-1][1]) + len(classes[-1][1]):]
        freqs = [int(f) for f in re.findall(r"\d+", after)][: len(classes)]
        if len(freqs) == len(classes):
            return {"classes": [[int(a), int(b)] for a, b in classes], "frequencies": freqs, "want": want}
    data = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", t)]
    if len(data) >= 3:
        return {"data": data, "want": want}
    return None


def _fmt(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _solve_stats(p: dict) -> Result:
    want = p.get("want") or ["mean", "median", "mode"]
    steps: list[Step] = []
    out_en, out_bn, vals = [], [], {}
    if "data" in p:
        d = p["data"]
        s = sorted(d)
        n = len(d)
        steps.append(Step(bn(f"মোট উপাত্ত n = {n}; ছোট থেকে বড় সাজিয়ে: {', '.join(_fmt(v) for v in s)}"),
                          f"n = {n}; in order: {', '.join(_fmt(v) for v in s)}"))
        if "mean" in want:
            m = sum(d) / n
            steps.append(Step(bn(f"গড় = সমষ্টি ÷ n = {_fmt(sum(d))} ÷ {n} = {_fmt(m)}"), f"Mean = sum ÷ n = {_fmt(sum(d))} ÷ {n} = {_fmt(m)}"))
            out_en.append(f"mean {_fmt(m)}"); out_bn.append(f"গড় {_fmt(m)}"); vals["mean"] = m
        if "median" in want:
            med = s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
            how = (f"{(n + 1) // 2}-তম পদ" if n % 2 else f"{n // 2}-তম ও {n // 2 + 1}-তম পদের গড়",
                   f"term {(n + 1) // 2}" if n % 2 else f"average of terms {n // 2} and {n // 2 + 1}")
            steps.append(Step(bn(f"মধ্যক = {how[0]} = {_fmt(med)}"), f"Median = {how[1]} = {_fmt(med)}"))
            out_en.append(f"median {_fmt(med)}"); out_bn.append(f"মধ্যক {_fmt(med)}"); vals["median"] = med
        if "mode" in want:
            modes = multimode(d)
            if len(modes) == len(set(d)):
                steps.append(Step("কোনো মান একাধিকবার নেই, তাই প্রচুরক নেই।", "No value repeats, so there is no mode."))
                out_en.append("no mode"); out_bn.append("প্রচুরক নেই")
            else:
                ms = ", ".join(_fmt(v) for v in modes)
                steps.append(Step(bn(f"সবচেয়ে বেশিবার আছে: {ms}, তাই প্রচুরক = {ms}"), f"Appears most often: {ms}, so mode = {ms}"))
                out_en.append(f"mode {ms}"); out_bn.append(f"প্রচুরক {ms}"); vals["mode"] = modes
    else:
        C, f = p["classes"], p["frequencies"]
        n = sum(f)
        h = C[0][1] - C[0][0] + 1
        mids = [(a + b) / 2 for a, b in C]
        steps.append(Step(bn(f"মোট গণসংখ্যা n = {n}, শ্রেণিব্যাপ্তি h = {h}"), f"Total frequency n = {n}, class width h = {h}"))
        if "mean" in want:
            fx = sum(m * fi for m, fi in zip(mids, f))
            steps.append(Step(bn("শ্রেণিমধ্যমান: " + ", ".join(_fmt(m) for m in mids)), "Class midpoints: " + ", ".join(_fmt(m) for m in mids)))
            steps.append(Step(bn(f"Σfx = {_fmt(fx)}; গড় = Σfx ÷ n = {_fmt(fx)} ÷ {n} = {_fmt(fx / n)}"), f"Σfx = {_fmt(fx)}; mean = Σfx ÷ n = {_fmt(fx)} ÷ {n} = {_fmt(fx / n)}"))
            out_en.append(f"mean {_fmt(fx / n)}"); out_bn.append(f"গড় {_fmt(fx / n)}"); vals["mean"] = fx / n
        if "median" in want:
            cum, k = 0, 0
            for k, fi in enumerate(f):
                if cum + fi >= n / 2:
                    break
                cum += fi
            L = C[k][0] - 0.5 if C[1][0] == C[0][1] + 1 else C[k][0]
            med = L + (n / 2 - cum) / f[k] * h
            steps.append(Step(bn(f"n/2 = {_fmt(n / 2)}; মধ্যক শ্রেণি {C[k][0]}-{C[k][1]}, L = {_fmt(L)}, Fc = {cum}, fm = {f[k]}"),
                              f"n/2 = {_fmt(n / 2)}; median class {C[k][0]}-{C[k][1]}, L = {_fmt(L)}, Fc = {cum}, fm = {f[k]}"))
            steps.append(Step(bn(f"মধ্যক = L + (n/2 − Fc)/fm × h = {_fmt(med)}"), f"Median = L + (n/2 − Fc)/fm × h = {_fmt(med)}"))
            out_en.append(f"median {_fmt(med)}"); out_bn.append(f"মধ্যক {_fmt(med)}"); vals["median"] = med
        if "mode" in want:
            k = max(range(len(f)), key=lambda i: f[i])
            f1 = f[k] - (f[k - 1] if k > 0 else 0)
            f2 = f[k] - (f[k + 1] if k + 1 < len(f) else 0)
            L = C[k][0] - 0.5 if C[1][0] == C[0][1] + 1 else C[k][0]
            mode = L + f1 / (f1 + f2) * h if f1 + f2 else L
            steps.append(Step(bn(f"প্রচুরক শ্রেণি {C[k][0]}-{C[k][1]}, f₁ = {f1}, f₂ = {f2}; প্রচুরক = L + f₁/(f₁ + f₂) × h = {_fmt(mode)}"),
                              f"Modal class {C[k][0]}-{C[k][1]}, f₁ = {f1}, f₂ = {f2}; mode = L + f₁/(f₁ + f₂) × h = {_fmt(mode)}"))
            out_en.append(f"mode {_fmt(mode)}"); out_bn.append(f"প্রচুরক {_fmt(mode)}"); vals["mode"] = mode
    return Result("statistics", ", ".join(out_en), bn(", ".join(out_bn)), steps, "আগে উপাত্তগুলো ছোট থেকে বড় সাজাও।",
                  "Put the data in order first.", vals)


register(Solver("statistics", 17, "পরিসংখ্যান", "Statistics", {"data": "list of numbers (raw data)", "classes": "for grouped data: list of [low, high]",
                "frequencies": "for grouped data", "want": "list of mean/median/mode"}, _rec_stats, _solve_stats,
                ["Find the mean, median and mode of 5, 8, 3, 8, 10, 7", "শ্রেণি 31-40, 41-50, 51-60, 61-70 গণসংখ্যা 4, 10, 6, 2 হলে গড় নির্ণয় কর"]))
