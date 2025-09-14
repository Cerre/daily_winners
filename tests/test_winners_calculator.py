from datetime import datetime
import pandas as pd
from src.winners_calculator import WinnersCalculator


class TestWinnersCalculator:
    def test_calculate_daily_winners_with_test_data(self) -> None:
        df = pd.read_csv(
            "test_data/sample_data.csv",
            sep=";",
            parse_dates=["Date"],
            date_format="%Y-%m-%d %H:%M:%S",
        )

        calculator = WinnersCalculator()
        winners = calculator.calculate_daily_winners(df)

        assert len(winners) == 3
        assert winners[0].name == "AddLife B"
        assert abs(winners[0].percent - 40.74) < 0.01
        assert winners[1].name == "NCC"
        assert abs(winners[1].percent - 1.68) < 0.01
        assert winners[2].name == "ABB"
        assert abs(winners[2].percent - 1.37) < 0.01

    def test_no_previous_day_data(self) -> None:
        data = {
            "Date": [datetime(2017, 1, 1, 12, 0)],
            "Kod": ["ABB"],
            "Kurs": [100.0],
        }
        df = pd.DataFrame(data)

        calculator = WinnersCalculator()
        winners = calculator.calculate_daily_winners(df)

        assert len(winners) == 0

    def test_ranking_order(self) -> None:
        data = {
            "Date": [
                datetime(2017, 1, 1, 12, 0),
                datetime(2017, 1, 1, 12, 0),
                datetime(2017, 1, 1, 12, 0),
                datetime(2017, 1, 2, 12, 0),
                datetime(2017, 1, 2, 12, 0),
                datetime(2017, 1, 2, 12, 0),
            ],
            "Kod": ["LOW", "MED", "HIGH", "LOW", "MED", "HIGH"],
            "Kurs": [100.0, 100.0, 100.0, 105.0, 110.0, 120.0],
        }
        df = pd.DataFrame(data)

        calculator = WinnersCalculator()
        winners = calculator.calculate_daily_winners(df)

        assert len(winners) == 3
        assert winners[0].rank == 1
        assert winners[0].name == "HIGH"
        assert winners[1].rank == 2
        assert winners[1].name == "MED"
        assert winners[2].rank == 3
        assert winners[2].name == "LOW"

    def test_only_one_winner(self) -> None:
        data = {
            "Date": [datetime(2017, 1, 1, 12, 0), datetime(2017, 1, 2, 12, 0)],
            "Kod": ["SINGLE", "SINGLE"],
            "Kurs": [100.0, 110.0],
        }
        df = pd.DataFrame(data)

        calculator = WinnersCalculator()
        winners = calculator.calculate_daily_winners(df)

        assert len(winners) == 1
        assert winners[0].rank == 1
        assert winners[0].name == "SINGLE"
        assert winners[0].percent == 10.0

    def test_only_two_winners(self) -> None:
        data = {
            "Date": [
                datetime(2017, 1, 1, 12, 0),
                datetime(2017, 1, 1, 12, 0),
                datetime(2017, 1, 2, 12, 0),
                datetime(2017, 1, 2, 12, 0),
            ],
            "Kod": ["FIRST", "SECOND", "FIRST", "SECOND"],
            "Kurs": [100.0, 200.0, 115.0, 210.0],
        }
        df = pd.DataFrame(data)

        calculator = WinnersCalculator()
        winners = calculator.calculate_daily_winners(df)

        assert len(winners) == 2
        assert winners[0].rank == 1
        assert winners[0].name == "FIRST"
        assert winners[0].percent == 15.0
        assert winners[1].rank == 2
        assert winners[1].name == "SECOND"
        assert winners[1].percent == 5.0

    def test_empty_winners_no_valid_stocks(self) -> None:
        data = {
            "Date": [datetime(2017, 1, 2, 12, 0)],
            "Kod": ["NEW_STOCK"],
            "Kurs": [100.0],
        }
        df = pd.DataFrame(data)

        calculator = WinnersCalculator()
        winners = calculator.calculate_daily_winners(df)

        assert len(winners) == 0

    def test_calculate_across_month_boundary(self) -> None:
        data = {
            "Date": [
                datetime(2017, 1, 31, 12, 0),
                datetime(2017, 1, 31, 12, 1),
                datetime(2017, 2, 1, 12, 0),
                datetime(2017, 2, 1, 12, 1),
            ],
            "Kod": ["AAPL", "MSFT", "AAPL", "MSFT"],
            "Kurs": [100.0, 200.0, 115.0, 210.0],
        }
        df = pd.DataFrame(data)

        calculator = WinnersCalculator()
        winners = calculator.calculate_daily_winners(df)

        assert len(winners) == 2
        assert winners[0].name == "AAPL"
        assert winners[0].percent == 15.0
        assert winners[1].name == "MSFT"
        assert winners[1].percent == 5.0

    def test_calculate_across_year_boundary(self) -> None:
        data = {
            "Date": [
                datetime(2017, 12, 31, 12, 0),
                datetime(2017, 12, 31, 12, 1),
                datetime(2018, 1, 1, 12, 0),
                datetime(2018, 1, 1, 12, 1),
            ],
            "Kod": ["TSLA", "NVDA", "TSLA", "NVDA"],
            "Kurs": [300.0, 500.0, 360.0, 525.0],
        }
        df = pd.DataFrame(data)

        calculator = WinnersCalculator()
        winners = calculator.calculate_daily_winners(df)

        assert len(winners) == 2
        assert winners[0].name == "TSLA"
        assert winners[0].percent == 20.0
        assert winners[1].name == "NVDA"
        assert winners[1].percent == 5.0