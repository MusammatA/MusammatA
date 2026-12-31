from __future__ import annotations

from datetime import datetime
from unittest import TestCase

from scripts.generate_profile_stats import (
    LOCAL_TZ,
    FIXES_END,
    FIXES_START,
    build_fixes_markdown,
    build_month_labels,
    clean_fix_title,
    collect_language_totals,
    count_commit_dates_by_month,
    group_bug_fixes,
    month_bins,
    month_shift,
    replace_fixes_section,
    validate_username,
)


class ValidateUsernameTests(TestCase):
    def test_accepts_valid_username(self) -> None:
        self.assertEqual(validate_username("MusammatA"), "MusammatA")

    def test_rejects_invalid_username(self) -> None:
        with self.assertRaises(ValueError):
            validate_username("../bad-name")


class MonthHelpersTests(TestCase):
    def test_month_shift_crosses_year_boundaries(self) -> None:
        self.assertEqual(month_shift(2026, 1, -1), (2025, 12))
        self.assertEqual(month_shift(2026, 12, 1), (2027, 1))

    def test_month_bins_uses_reference_date(self) -> None:
        reference = datetime(2026, 7, 30, tzinfo=LOCAL_TZ)
        self.assertEqual(
            month_bins(4, reference=reference),
            [(2026, 4), (2026, 5), (2026, 6), (2026, 7)],
        )

    def test_build_month_labels(self) -> None:
        self.assertEqual(build_month_labels([(2026, 1), (2026, 2)]), ["Jan", "Feb"])


class AggregationTests(TestCase):
    def test_collect_language_totals(self) -> None:
        totals = collect_language_totals(
            [
                {"Python": 100, "HTML": 50},
                {"Python": 25, "CSS": 10},
            ]
        )
        self.assertEqual(totals, [("Python", 125), ("HTML", 50), ("CSS", 10)])

    def test_count_commit_dates_by_month(self) -> None:
        bins = [(2026, 6), (2026, 7)]
        commits = [
            datetime(2026, 6, 10, tzinfo=LOCAL_TZ),
            datetime(2026, 6, 15, tzinfo=LOCAL_TZ),
            datetime(2026, 7, 1, tzinfo=LOCAL_TZ),
        ]
        self.assertEqual(count_commit_dates_by_month(commits, bins), [2, 1])


class BugFixTests(TestCase):
    def test_clean_fix_title(self) -> None:
        self.assertEqual(clean_fix_title("fix(cli): remove bad flag"), "Remove bad flag")
        self.assertEqual(clean_fix_title("Fix broken login"), "Fix broken login")
        self.assertIsNone(clean_fix_title("Add fixtures"))
        self.assertIsNone(clean_fix_title("feat: new page"))

    def test_groups_fixes_and_skips_small_projects(self) -> None:
        def pull(repo: str, number: int, title: str) -> dict:
            return {
                "title": title,
                "number": number,
                "html_url": f"https://github.com/{repo}/pull/{number}",
                "repository_url": f"https://api.github.com/repos/{repo}",
            }

        stars = {"a/big": 5000, "b/huge": 9000, "c/class": 2}
        projects = group_bug_fixes(
            [
                pull("a/big", 1, "fix: one"),
                pull("a/big", 2, "fix: two [x]"),
                pull("a/big", 3, "docs: nope"),
                pull("b/huge", 4, "fix: three"),
                pull("c/class", 5, "fix: four"),
            ],
            lambda name: {"full_name": name, "stargazers_count": stars[name]},
        )
        self.assertEqual([(p["name"], len(p["fixes"])) for p in projects], [("b/huge", 1), ("a/big", 2)])
        section = build_fixes_markdown(projects)
        self.assertIn("3 bugs slayed by Bjorn, with fixes merged into 2 open-source projects", section)
        self.assertEqual(section.count("a/big"), 0)  # projects appear once, in the card

    def test_replace_section_is_repeatable_and_keeps_the_rest(self) -> None:
        readme = f"top\n{FIXES_START}\nold\n{FIXES_END}\nbottom\n"
        once = replace_fixes_section(readme, "new")
        self.assertEqual(once, f"top\n{FIXES_START}\nnew\n{FIXES_END}\nbottom\n")
        self.assertEqual(replace_fixes_section(once, "new"), once)
        with self.assertRaises(ValueError):
            replace_fixes_section("no markers", "new")
