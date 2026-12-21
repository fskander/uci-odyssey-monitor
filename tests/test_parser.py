"""Integration unit tests verifying HTML parser against real UCI schedule dumps."""

import os
import unittest
from uci_monitor.parser import CinemaScheduleParser

SAMPLE_PAGE_PATH = os.path.join(os.path.dirname(__file__), "..", "sample_page.html")
FILM_PAGE_PATH = os.path.join(os.path.dirname(__file__), "..", "film_page.html")


class TestCinemaScheduleParser(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with open(SAMPLE_PAGE_PATH, "r", encoding="utf-8") as f:
            cls.sample_html = f.read()
        with open(FILM_PAGE_PATH, "r", encoding="utf-8") as f:
            cls.film_html = f.read()

    def test_sample_page_extraction(self):
        parser = CinemaScheduleParser(target_titles=["The Odyssey", "Die Odyssee"], target_film_id="407923")
        all_perfs, matching = parser.parse_all_and_filtered(self.sample_html)

        self.assertEqual(len(all_perfs), 40, f"Expected 40 Odyssee sessions, found {len(all_perfs)}")
        self.assertEqual(len(matching), 6, f"Expected 6 IMAX OmU sessions, found {len(matching)}")

        expected_sessions = [
            ("2026-09-10", "22:30", "DC5F1000023ZIQERCX"),
            ("2026-09-11", "22:30", "EC5F1000023ZIQERCX"),
            ("2026-09-12", "14:30", "FC5F1000023ZIQERCX"),
            ("2026-09-13", "13:00", "0D5F1000023ZIQERCX"),
            ("2026-09-14", "15:00", "1D5F1000023ZIQERCX"),
            ("2026-09-16", "14:20", "2D5F1000023ZIQERCX"),
        ]

        for i, (exp_date, exp_time, exp_id) in enumerate(expected_sessions):
            actual = matching[i]
            self.assertEqual(actual.date, exp_date)
            self.assertEqual(actual.time, exp_time)
            self.assertEqual(actual.performance_id, exp_id)
            self.assertEqual(actual.auditorium, "Kino 01 IMAX")
            self.assertTrue(actual.is_imax)
            self.assertTrue(actual.is_omu)
            self.assertFalse(actual.is_isense)
            self.assertFalse(actual.is_german_dub)
            self.assertIn(exp_id, actual.booking_url)
            self.assertIn(exp_id, actual.direct_booking_url)
            self.assertIn("site_id=82", actual.direct_booking_url)

    def test_film_page_extraction(self):
        parser = CinemaScheduleParser(target_titles=["The Odyssey", "Die Odyssee"], target_film_id="407923")
        all_perfs, matching = parser.parse_all_and_filtered(self.film_html)

        self.assertEqual(len(all_perfs), 40)
        self.assertEqual(len(matching), 6)

        expected_perf_ids = {
            "DC5F1000023ZIQERCX",
            "EC5F1000023ZIQERCX",
            "FC5F1000023ZIQERCX",
            "0D5F1000023ZIQERCX",
            "1D5F1000023ZIQERCX",
            "2D5F1000023ZIQERCX",
        }
        actual_perf_ids = {p.performance_id for p in matching}
        self.assertEqual(actual_perf_ids, expected_perf_ids)

    def test_title_matching_variants(self):
        # Match using English title
        parser_en = CinemaScheduleParser(target_titles=["The Odyssey"], target_film_id="407923")
        _, matching_en = parser_en.parse_all_and_filtered(self.sample_html)
        self.assertEqual(len(matching_en), 6)

        # Match using German title
        parser_de = CinemaScheduleParser(target_titles=["Die Odyssee"], target_film_id=None)
        _, matching_de = parser_de.parse_all_and_filtered(self.sample_html)
        self.assertEqual(len(matching_de), 6)

        # Non-matching title should return 0
        parser_none = CinemaScheduleParser(target_titles=["Random Unrelated Title"], target_film_id=None)
        _, matching_none = parser_none.parse_all_and_filtered(self.sample_html)
        self.assertEqual(len(matching_none), 0)

    def test_dune_part_three_new_booking_link_format(self):
        synthetic_html = """
        <html>
          <head>
            <meta property="uci:cinema" content="Berlin - East Side Gallery | Luxe">
            <meta property="uci:cinemaId" content="82">
          </head>
          <body>
            <a href="/film/dune/100001">Dune</a>
            <a href="/film/dune-part-two/200002">Dune: Part Two</a>
            <a href="/film/dune-part-three/412575">Dune: Part Three</a>

            <a href="https://buchung.uci-kinowelt.de/?perf_id=DUNE_IMAX_OMU_1&amp;site_id=82"
               class="badge badge-performance attribute attribute-imax attribute-omu attribute-465"
               data-time="20:15"
               data-date="20261223"
               data-version="imax|omu|2d|465"
               data-tracking-time="20:15"
               data-tracking-date="2026-12-23"
               data-tracking-auditorium="Kino 01 IMAX"
               data-tracking-location="Berlin - East Side Gallery | Luxe"
               data-tracking-film-id="412575">
              <span>20:15</span>
              <span class="performance-badge__subtext">OmU</span>
            </a>

            <a href="https://buchung.uci-kinowelt.de/?perf_id=DUNE_IMAX_OV_1&amp;site_id=82"
               class="badge badge-performance attribute attribute-imax attribute-ov attribute-465"
               data-time="17:00"
               data-date="20261223"
               data-version="imax|ov|2d|465"
               data-tracking-time="17:00"
               data-tracking-date="2026-12-23"
               data-tracking-auditorium="Kino 01 IMAX"
               data-tracking-location="Berlin - East Side Gallery | Luxe"
               data-tracking-film-id="412575">
              <span>17:00</span>
              <span class="performance-badge__subtext">OV</span>
            </a>

            <a href="https://buchung.uci-kinowelt.de/?perf_id=DUNE_IMAX_DE_1&amp;site_id=82"
               class="badge badge-performance attribute attribute-imax attribute-465"
               data-time="13:30"
               data-date="20261223"
               data-version="imax|2d|465"
               data-tracking-time="13:30"
               data-tracking-date="2026-12-23"
               data-tracking-auditorium="Kino 01 IMAX"
               data-tracking-location="Berlin - East Side Gallery | Luxe"
               data-tracking-film-id="412575">
              <span>13:30</span>
            </a>

            <a href="https://buchung.uci-kinowelt.de/?perf_id=DUNE_ISENSE_OMU_1&amp;site_id=82"
               class="badge badge-performance attribute attribute-isense attribute-omu attribute-465"
               data-time="21:00"
               data-date="20261223"
               data-version="isens|omu|2d|465"
               data-tracking-time="21:00"
               data-tracking-date="2026-12-23"
               data-tracking-auditorium="Kino 02 iSense"
               data-tracking-location="Berlin - East Side Gallery | Luxe"
               data-tracking-film-id="412575">
              <span>21:00</span>
              <span class="performance-badge__subtext">OmU</span>
            </a>

            <a href="https://buchung.uci-kinowelt.de/?perf_id=DUNE_2D_OMU_1&amp;site_id=82"
               class="badge badge-performance attribute attribute-omu attribute-465"
               data-time="18:00"
               data-date="20261223"
               data-version="omu|2d|465"
               data-tracking-time="18:00"
               data-tracking-date="2026-12-23"
               data-tracking-auditorium="Kino 05"
               data-tracking-location="Berlin - East Side Gallery | Luxe"
               data-tracking-film-id="412575">
              <span>18:00</span>
              <span class="performance-badge__subtext">OmU</span>
            </a>

            <a href="https://buchung.uci-kinowelt.de/?perf_id=DUNE_PART1_IMAX_OMU&amp;site_id=82"
               class="badge badge-performance attribute attribute-imax attribute-omu attribute-465"
               data-time="19:00"
               data-date="20261223"
               data-version="imax|omu|2d|465"
               data-tracking-time="19:00"
               data-tracking-date="2026-12-23"
               data-tracking-auditorium="Kino 01 IMAX"
               data-tracking-location="Berlin - East Side Gallery | Luxe"
               data-tracking-film-id="100001">
              <span>19:00</span>
              <span class="performance-badge__subtext">OmU</span>
            </a>

            <a href="https://buchung.uci-kinowelt.de/?perf_id=DUNE_PART2_IMAX_OMU&amp;site_id=82"
               class="badge badge-performance attribute attribute-imax attribute-omu attribute-465"
               data-time="22:00"
               data-date="20261223"
               data-version="imax|omu|2d|465"
               data-tracking-time="22:00"
               data-tracking-date="2026-12-23"
               data-tracking-auditorium="Kino 01 IMAX"
               data-tracking-location="Berlin - East Side Gallery | Luxe"
               data-tracking-film-id="200002">
              <span>22:00</span>
              <span class="performance-badge__subtext">OmU</span>
            </a>
          </body>
        </html>
        """
        parser = CinemaScheduleParser()
        all_perfs, matching = parser.parse_all_and_filtered(synthetic_html)

        self.assertEqual(len(all_perfs), 5)
        self.assertEqual(len(matching), 1)
        perf = matching[0]
        self.assertEqual(perf.performance_id, "DUNE_IMAX_OMU_1")
        self.assertEqual(perf.site_id, "82")
        self.assertEqual(perf.film_id, "412575")
        self.assertEqual(perf.film_title, "Dune: Part Three")
        self.assertEqual(perf.direct_booking_url, "https://buchung.uci-kinowelt.de/?perf_id=DUNE_IMAX_OMU_1&site_id=82")
        self.assertNotIn("&amp;", perf.booking_path)
        self.assertNotIn("&amp;", perf.direct_booking_url)
        self.assertTrue(perf.is_imax)
        self.assertTrue(perf.is_omu)
        self.assertFalse(perf.is_isense)
        self.assertFalse(perf.is_german_dub)

    def test_dune_title_matching_excludes_earlier_parts(self):
        parser = CinemaScheduleParser(target_film_id=None)
        self.assertTrue(parser._is_title_match("Dune: Part Three"))
        self.assertTrue(parser._is_title_match("Dune - Part Three"))
        self.assertTrue(parser._is_title_match("Dune: Part 3"))
        self.assertTrue(parser._is_title_match("Dune: Teil 3"))
        self.assertTrue(parser._is_title_match("Dune: Messiah"))
        self.assertFalse(parser._is_title_match("Dune"))
        self.assertFalse(parser._is_title_match("Dune: Part One"))
        self.assertFalse(parser._is_title_match("Dune: Part Two"))


if __name__ == "__main__":
    unittest.main()
