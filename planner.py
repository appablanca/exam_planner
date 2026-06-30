from itertools import product
from datetime import datetime

# --------------------------------------------------
# INPUT
# Her sınav için mümkün tarihler
possible_dates = {
    "Exam 1": ["2026-07-10", "2026-07-12", "2026-07-15"],
    "Exam 2": ["2026-07-11", "2026-07-15"],
    "Exam 3": ["2026-07-13", "2026-07-16"],
}

# Her sınav için tercih ettiğin tarihler
preferred_dates = {
    "Exam 1": ["2026-07-12"],
    "Exam 2": ["2026-07-15"],
    "Exam 3": ["2026-07-13"],
}

# Aynı güne iki sınav koymak istemiyorsan True yap
NO_SAME_DAY = True
# --------------------------------------------------


def parse_date(date_str):
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def score_combination(combination):
    """
    Skor ne kadar düşükse o kadar iyi.
    0 = tam preferred date
    Daha büyük skor = preferred date'den uzak
    """
    total_score = 0

    for exam, chosen_date in combination.items():
        chosen = parse_date(chosen_date)

        prefs = preferred_dates.get(exam, [])

        if not prefs:
            continue

        preferred_distances = [
            abs((chosen - parse_date(pref)).days)
            for pref in prefs
        ]

        total_score += min(preferred_distances)

    return total_score


def generate_all_variations(possible_dates):
    exams = list(possible_dates.keys())
    date_lists = [possible_dates[exam] for exam in exams]

    variations = []

    for dates in product(*date_lists):
        combination = dict(zip(exams, dates))

        if NO_SAME_DAY:
            if len(set(dates)) < len(dates):
                continue

        score = score_combination(combination)
        variations.append((score, combination))

    variations.sort(key=lambda x: x[0])

    return variations


all_variations = generate_all_variations(possible_dates)

print(f"Total valid variations: {len(all_variations)}\n")

for i, (score, combination) in enumerate(all_variations, start=1):
    print(f"Variation {i} | Score: {score}")
    for exam, date in combination.items():
        mark = "⭐" if date in preferred_dates.get(exam, []) else ""
        print(f"  {exam}: {date} {mark}")
    print()