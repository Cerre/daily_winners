import os
import tempfile
import time
from unittest.mock import Mock, patch
from src.main import WinnersService


class TestCaching:
    def setup_method(self):
        self.test_data = """Date;Kod;Kurs
2017-01-01 12:00:00;ABB;100
2017-01-01 12:00:01;NCC;200
2017-01-02 12:00:00;ABB;110
2017-01-02 12:00:01;NCC;220"""

        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        self.temp_file.write(self.test_data)
        self.temp_file.flush()
        self.temp_file.close()

    def teardown_method(self):
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_caching_disabled_calculates_both_times(self):
        """Test that with caching disabled, winners are calculated on every call"""
        service = WinnersService(self.temp_file.name, caching_enabled=False)

        with patch.object(service.winners_calculator, 'calculate_daily_winners') as mock_calc:
            mock_calc.return_value = []
            
            service.get_winners()
            service.get_winners()

            assert mock_calc.call_count == 2

    def test_caching_enabled_calculates_once(self):
        """Test that with caching enabled, winners are calculated only once if file unchanged"""
        service = WinnersService(self.temp_file.name, caching_enabled=True)

        # Mock the calculate_daily_winners method to track calls
        with patch.object(service.winners_calculator, 'calculate_daily_winners') as mock_calc:
            mock_calc.return_value = []

            # Call get_winners twice
            service.get_winners()
            service.get_winners()

            # Should be called only once since caching is enabled and file unchanged
            assert mock_calc.call_count == 1

    def test_file_modification_updates_cache(self):
        """Test that modifying the file causes cache to be refreshed"""
        service = WinnersService(self.temp_file.name, caching_enabled=True)

        # Mock the calculate_daily_winners method to track calls
        with patch.object(service.winners_calculator, 'calculate_daily_winners') as mock_calc:
            mock_calc.return_value = []

            # First call
            service.get_winners()
            assert mock_calc.call_count == 1

            # Modify the file by appending data
            time.sleep(0.1)  # Ensure different modification time
            with open(self.temp_file.name, 'a') as f:
                f.write("\n2017-01-02 12:00:02;TEST;300")

            # Second call after file modification
            service.get_winners()

            # Should be called twice - once initially, once after file change
            assert mock_calc.call_count == 2

            # Third call without file change
            service.get_winners()

            # Should still be 2 calls since file wasn't modified again
            assert mock_calc.call_count == 2