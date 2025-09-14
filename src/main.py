import argparse
import os

import logging
import pandas as pd
import uvicorn
from fastapi import FastAPI, HTTPException, Depends

from src.winners_calculator import WinnersCalculator

app = FastAPI(title="Daily Winners API", version="1.0.0")
logger = logging.getLogger(__name__)

class WinnersService:
    def __init__(self, csv_path: str, caching_enabled: bool = False):
        self.csv_path = csv_path
        self.caching_enabled = caching_enabled
        self.cached_winners = None
        self.last_file_mtime = None
        self.winners_calculator = WinnersCalculator()
        logger.info(f"WinnersService initialized with CSV path: {csv_path}, caching: {caching_enabled}")

    
    def get_winners(self):
        try:
            if not self.caching_enabled:
                return self._calculate_fresh_winners()

            return self._get_cached_or_fresh_winners()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error calculating winners: {str(e)}")

    def _calculate_fresh_winners(self):
        df = self._load_csv_data()
        winners = self.winners_calculator.calculate_daily_winners(df)
        logger.debug(f"Calculated {len(winners)} winners (caching disabled)")
        return [winner.__dict__ for winner in winners]

    def _get_cached_or_fresh_winners(self):
        current_mtime = os.path.getmtime(self.csv_path)

        if self._cache_is_stale(current_mtime):
            self._refresh_cache(current_mtime)
            logger.debug(f"Calculated {len(self.cached_winners)} winners")
        else:
            logger.debug("Using cached winners")

        return self.cached_winners

    def _cache_is_stale(self, current_mtime):
        return self.last_file_mtime != current_mtime

    def _refresh_cache(self, current_mtime):
        df = self._load_csv_data()
        winners = self.winners_calculator.calculate_daily_winners(df)
        self.cached_winners = [winner.__dict__ for winner in winners]
        self.last_file_mtime = current_mtime
    
    def _load_csv_data(self) -> pd.DataFrame:
        try:
            df = pd.read_csv(
                self.csv_path,
                sep=";",
                parse_dates=["Date"],
                date_format="%Y-%m-%d %H:%M:%S",
            )
            return df
            
        except FileNotFoundError:
            raise HTTPException(status_code=404, detail=f"CSV file not found: {self.csv_path}")
        except pd.errors.ParserError as e:
            raise HTTPException(status_code=400, detail=f"Error parsing CSV: {str(e)}")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Unexpected error loading CSV: {str(e)}")

def get_winners_service() -> WinnersService:
    return app.state.winners_service


@app.get("/winners")
async def get_winners(service: WinnersService = Depends(get_winners_service)):
    winners = service.get_winners()
    return {"winners": winners}


@app.get("/health")
async def health_check():
    csv_configured = hasattr(app.state, 'winners_service') and app.state.winners_service is not None
    return {"status": "healthy", "csv_configured": csv_configured}


def main():
    parser = argparse.ArgumentParser(description="Daily Winners REST API")
    parser.add_argument(
        "--file-path", 
        required=True, 
        help="Path to the CSV database file"
    )
    parser.add_argument(
        "--host", 
        default="127.0.0.1", 
        help="Host to bind the server to (default: 127.0.0.1)"
    )
    parser.add_argument(
        "--port", 
        type=int, 
        default=8000, 
        help="Port to bind the server to (default: 8000)"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Level of logging info"
    )
    parser.add_argument(
        "--enable-caching",
        action="store_true",
        help="Enable caching to avoid recalculating winners on every request"
    )
    
    args = parser.parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level))

    app.state.winners_service = WinnersService(args.file_path, caching_enabled=args.enable_caching)
    
    print(f"Starting Daily Winners API...")
    print(f"CSV file: {args.file_path}")
    print(f"Server will be available at: http://{args.host}:{args.port}")
    print(f"API documentation at: http://{args.host}:{args.port}/docs")
    
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
