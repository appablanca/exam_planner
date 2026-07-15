from itertools import product
from datetime import datetime

possible_dates = {
    "ADS": [
        "2026-08-12",
        "2026-08-13",
        "2026-08-14",
        "2026-09-10",
        "2026-09-11",
        "2026-09-14",
        "2026-09-15",
    ],
    "AE": [
        "2026-08-18",
        "2026-08-19",
        "2026-08-20",
        "2026-09-14",
    ],
    "PA": [
        "2026-08-13",
        "2026-08-25",
        "2026-08-26",
        "2026-09-09",
        "2026-09-29",
    ],
    "FGCTA": [
        "2026-08-10",
        "2026-08-11",
        "2026-08-12",
        "2026-09-08",
        "2026-09-09",
        "2026-09-10",
        "2026-09-11",
        "2026-09-14",
        "2026-09-15",
        "2026-09-16",
    ],
}


MIN_DAYS_BETWEEN_EXAMS = 7


EXAM_PERIOD_START = "2026-08-01"

EXAM_PERIOD_END = "2026-09-30"


NO_SAME_DAY = True

OUTPUT_FILE = "exam_variations" + str(MIN_DAYS_BETWEEN_EXAMS) + ".txt"

# --------------------------------------------------


def parse_date(date_str):

    return datetime.strptime(date_str, "%Y-%m-%d").date()


def is_inside_exam_period(date_str):

    date = parse_date(date_str)

    start = parse_date(EXAM_PERIOD_START)

    end = parse_date(EXAM_PERIOD_END)

    return start <= date <= end


def satisfies_min_days_between_exams(combination):
    dates = list(combination.values())

    parsed_dates = [parse_date(d) for d in dates]

    for i in range(len(parsed_dates)):

        for j in range(i + 1, len(parsed_dates)):

            diff = abs((parsed_dates[i] - parsed_dates[j]).days)

            if diff < MIN_DAYS_BETWEEN_EXAMS:

                return False

    return True


def score_combination(combination):
    parsed_dates = sorted(parse_date(d) for d in combination.values())

    gaps = [
        (parsed_dates[i + 1] - parsed_dates[i]).days
        for i in range(len(parsed_dates) - 1)
    ]

    if not gaps:

        return 0

    return (-min(gaps), -sum(gaps))


def generate_valid_variations(possible_dates):

    exams = list(possible_dates.keys())

    filtered_dates = {}

    for exam, dates in possible_dates.items():

        valid_dates = [date for date in dates if is_inside_exam_period(date)]

        if not valid_dates:

            print(f"Warning: {exam} için verilen aralıkta hiç tarih yok.")

        filtered_dates[exam] = valid_dates

    date_lists = [filtered_dates[exam] for exam in exams]

    variations = []

    for dates in product(*date_lists):

        combination = dict(zip(exams, dates))

        if NO_SAME_DAY and len(set(dates)) < len(dates):

            continue

        if not satisfies_min_days_between_exams(combination):

            continue

        score = score_combination(combination)

        variations.append((score, combination))

    variations.sort(key=lambda x: x[0])

    return variations


all_variations = generate_valid_variations(possible_dates)

grouped_variations = {}

for score, combination in all_variations:
    sorted_items = sorted(combination.items(), key=lambda item: parse_date(item[1]))
    exam_sequence = tuple(exam for exam, _ in sorted_items)
    grouped_variations.setdefault(exam_sequence, []).append((score, sorted_items))

with open(OUTPUT_FILE, "w", encoding="utf-8") as output_file:
    print(f"Total valid variations: {len(all_variations)}", file=output_file)
    print(f"Total order groups: {len(grouped_variations)}\n", file=output_file)

    for exam_sequence, variations in grouped_variations.items():
        group_name = " - ".join(exam_sequence)

        print("=" * 50, file=output_file)
        print(f"ORDER GROUP: {group_name}", file=output_file)
        print(f"Variations in group: {len(variations)}", file=output_file)
        print("=" * 50, file=output_file)

        for i, (score, sorted_items) in enumerate(variations, start=1):
            print(f"Variation {i}", file=output_file)

            for exam, date in sorted_items:
                print(f"  {date}: {exam}", file=output_file)

            print(file=output_file)
