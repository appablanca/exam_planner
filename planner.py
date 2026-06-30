from itertools import product
from datetime import datetime


possible_dates = {
    "ADS": ["2026-08-12", "2026-08-13", "2026-09-10", "2026-09-11", "2026-09-14", "2026-09-15"],
    "AE": ["2026-08-18", "2026-08-19","2026-08-20", "2026-09-14", "2026-10-12" , "2026-10-13", "2026-11-11" ,"2026-11-12"]
}



MIN_DAYS_BETWEEN_EXAMS = 14



EXAM_PERIOD_START = "2026-08-14"

EXAM_PERIOD_END = "2026-10-01"


NO_SAME_DAY = True

# --------------------------------------------------

def parse_date(date_str):

    return datetime.strptime(date_str, "%Y-%m-%d").date()

def is_inside_exam_period(date_str):

    date = parse_date(date_str)

    start = parse_date(EXAM_PERIOD_START)

    end = parse_date(EXAM_PERIOD_END)

    return start <= date <= end

def satisfies_min_days_between_exams(combination):

    """

    Her sınav çifti arasında en az MIN_DAYS_BETWEEN_EXAMS gün var mı?

    """

    dates = list(combination.values())

    parsed_dates = [parse_date(d) for d in dates]

    for i in range(len(parsed_dates)):

        for j in range(i + 1, len(parsed_dates)):

            diff = abs((parsed_dates[i] - parsed_dates[j]).days)

            if diff < MIN_DAYS_BETWEEN_EXAMS:

                return False

    return True

def score_combination(combination):

    """

    Skor küçükse kombinasyon daha iyi.

    Burada amaç sınavları mümkün olduğunca yaymak.

    Daha büyük minimum aralık daha iyi olduğu için negatif skor kullanıyoruz.

    """

    parsed_dates = sorted(parse_date(d) for d in combination.values())

    gaps = [

        (parsed_dates[i + 1] - parsed_dates[i]).days

        for i in range(len(parsed_dates) - 1)

    ]

    if not gaps:

        return 0

    # Önce minimum boşluğu büyütmeye çalışır,

    # sonra toplam boşluğu büyütmeye çalışır.

    return (-min(gaps), -sum(gaps))

def generate_valid_variations(possible_dates):

    exams = list(possible_dates.keys())

    # Önce tarih aralığı dışında kalan possible date'leri ele

    filtered_dates = {}

    for exam, dates in possible_dates.items():

        valid_dates = [

            date for date in dates

            if is_inside_exam_period(date)

        ]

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

print(f"Total valid variations: {len(all_variations)}\n")

for i, (score, combination) in enumerate(all_variations, start=1):

    print(f"Variation {i}")

    # Tarihe göre sıralı yazdır

    sorted_items = sorted(

        combination.items(),

        key=lambda item: parse_date(item[1])

    )

    for exam, date in sorted_items:

        print(f"  {date}: {exam}")

    print()