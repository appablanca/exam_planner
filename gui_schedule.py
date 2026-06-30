from itertools import product
from datetime import datetime
from nicegui import ui

# --------------------------------------------------
# Helpers
# --------------------------------------------------

def parse_date(date_str: str):
    """
    Accepts:
    - YYYY-MM-DD
    - YYYY/MM/DD
    """
    return datetime.strptime(date_str.replace("/", "-"), "%Y-%m-%d").date()


def normalize_date(date_str: str) -> str:
    return date_str.replace("/", "-")


def parse_period(period_value):
    """
    NiceGUI date_input(range_input=True) can return strings like:
    '2026-07-10 - 2026-07-31'

    Depending on version/browser it may use slashes:
    '2026/07/10 - 2026/07/31'
    """
    if not period_value:
        raise ValueError("Exam period is empty.")

    value = str(period_value).replace("/", "-")
    parts = [part.strip() for part in value.split(" - ")]

    if len(parts) != 2:
        raise ValueError("Exam period must be a date range.")

    start, end = parts
    start_date = parse_date(start)
    end_date = parse_date(end)

    if start_date > end_date:
        raise ValueError("Exam period start must be before end.")

    return start, end


def is_inside_period(date_str: str, start: str, end: str) -> bool:
    date = parse_date(date_str)
    return parse_date(start) <= date <= parse_date(end)


def satisfies_min_days_between_exams(combination, min_gap: int) -> bool:
    dates = [parse_date(date) for date in combination.values()]

    for i in range(len(dates)):
        for j in range(i + 1, len(dates)):
            diff = abs((dates[i] - dates[j]).days)
            if diff < min_gap:
                return False

    return True


def generate_valid_variations(possible_dates, min_gap: int):
    exams = list(possible_dates.keys())
    date_lists = [possible_dates[exam] for exam in exams]

    variations = []

    for dates in product(*date_lists):
        combination = dict(zip(exams, dates))

        if satisfies_min_days_between_exams(combination, min_gap):
            variations.append(combination)

    return variations


def sorted_combination(combination):
    return sorted(combination.items(), key=lambda item: parse_date(item[1]))


def short_date(date_str: str) -> str:
    d = parse_date(date_str)
    return d.strftime("%d.%m.%Y")


# --------------------------------------------------
# UI state
# --------------------------------------------------

date_pickers = {}

ui.dark_mode().enable()

ui.add_head_html("""
<style>
body {
    background: linear-gradient(135deg, #111827 0%, #1f2937 45%, #0f172a 100%);
}

.app-card {
    border-radius: 18px;
    background: rgba(31, 41, 55, 0.92);
    border: 1px solid rgba(255,255,255,0.08);
}

.exam-card {
    border-radius: 16px;
    background: rgba(17, 24, 39, 0.85);
    border: 1px solid rgba(255,255,255,0.08);
}

.result-card {
    border-radius: 16px;
    background: rgba(15, 23, 42, 0.90);
    border: 1px solid rgba(34, 197, 94, 0.25);
}

.small-muted {
    color: #9ca3af;
    font-size: 0.9rem;
}
</style>
""")


# --------------------------------------------------
# Layout
# --------------------------------------------------

with ui.column().classes("w-full max-w-6xl mx-auto p-6 gap-6"):

    with ui.card().classes("app-card w-full p-6"):
        ui.label("Exam Schedule Generator").classes("text-3xl font-bold")
        ui.label("Select an exam period, minimum gap, and possible dates for each exam.").classes("small-muted")

        with ui.row().classes("w-full gap-4 mt-4 items-end"):
            period_input = ui.date_input(
                "Exam period",
                value="2026-07-10 - 2026-07-31",
                range_input=True,
            ).classes("w-72")

            gap_input = ui.number(
                "Minimum days between exams",
                value=2,
                min=0,
                max=60,
                step=1,
                precision=0,
            ).classes("w-64")

        exams_input = ui.textarea(
            "Exam names, one per line",
            value="ADS\nAE\nFGCTA",
        ).classes("w-full mt-4").props("outlined autogrow")

        ui.label("Example: ADS, AE, FGCTA. Write each exam on a new line.").classes("small-muted")

    picker_container = ui.column().classes("w-full gap-4")
    results_container = ui.column().classes("w-full gap-4")


    def build_exam_pickers():
        picker_container.clear()
        results_container.clear()
        date_pickers.clear()

        try:
            start, end = parse_period(period_input.value)
        except ValueError as e:
            ui.notify(str(e), color="negative")
            return

        exams = [
            line.strip()
            for line in exams_input.value.splitlines()
            if line.strip()
        ]

        if not exams:
            ui.notify("Add at least one exam.", color="negative")
            return

        with picker_container:
            with ui.card().classes("app-card w-full p-5"):
                ui.label("Select possible dates").classes("text-2xl font-bold")
                ui.label(f"Allowed period: {short_date(start)} – {short_date(end)}").classes("small-muted")

                with ui.grid(columns=3).classes("w-full gap-4 mt-4"):
                    for exam in exams:
                        with ui.card().classes("exam-card p-4"):
                            ui.label(exam).classes("text-xl font-semibold")
                            ui.label("Pick all possible exam dates.").classes("small-muted")

                            picker = ui.date(value=[]).props("multiple mask=YYYY-MM-DD")
                            picker.classes("mt-2")

                            date_pickers[exam] = picker

                ui.button(
                    "Generate schedules",
                    on_click=generate_schedules,
                ).classes("mt-4").props("color=positive unelevated")


    def generate_schedules():
        results_container.clear()

        try:
            start, end = parse_period(period_input.value)
        except ValueError as e:
            ui.notify(str(e), color="negative")
            return

        min_gap = int(gap_input.value or 0)

        possible_dates = {}

        for exam, picker in date_pickers.items():
            selected = picker.value

            if not selected:
                ui.notify(f"No possible dates selected for {exam}.", color="negative")
                return

            normalized = sorted(normalize_date(date) for date in selected)

            outside = [
                date for date in normalized
                if not is_inside_period(date, start, end)
            ]

            if outside:
                ui.notify(
                    f"{exam} has dates outside the selected exam period: {outside}",
                    color="negative",
                )
                return

            possible_dates[exam] = normalized

        variations = generate_valid_variations(possible_dates, min_gap)

        with results_container:
            with ui.card().classes("app-card w-full p-5"):
                ui.label("Results").classes("text-2xl font-bold")
                ui.label(
                    f"{len(variations)} valid schedule(s) found with minimum gap {min_gap} day(s)."
                ).classes("small-muted")

                if not variations:
                    ui.label("No valid variations found. Try lowering the gap or adding more possible dates.").classes(
                        "text-red-300 mt-4"
                    )
                    return

                with ui.grid(columns=2).classes("w-full gap-4 mt-4"):
                    for i, variation in enumerate(variations, start=1):
                        with ui.card().classes("result-card p-4"):
                            ui.label(f"Variation {i}").classes("text-lg font-bold text-green-300")

                            for exam, date in sorted_combination(variation):
                                with ui.row().classes("w-full justify-between"):
                                    ui.label(exam).classes("font-medium")
                                    ui.label(short_date(date)).classes("text-gray-300")


    with ui.row().classes("w-full"):
        ui.button(
            "Build exam pickers",
            on_click=build_exam_pickers,
        ).props("color=primary unelevated").classes("px-6 py-2")

ui.run(title="Exam Schedule Generator")