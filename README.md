# Daily Winners API

A FastAPI REST service that calculates the top 3 daily stock winners based on percentage gains from CSV data.

## Features

- **REST API** with `/winners` and `/health` endpoints
- **Daily winner calculations** - top 3 stocks by percentage gain
- **Configurable caching** - file-based caching with modification time detection
- **Comprehensive testing** - unit tests for business logic and caching behavior

## Requirements

- Python 3.12+
- uv (for dependency management)

## Installation

```bash
# Clone the repository
git clone git@github.com:Cerre/daily_winners.git
cd daily_winners

# Install dependencies
make install
```

## Usage

### Running the API

```bash
# Basic usage (no caching)
make run

# With caching enabled
make run-cached

# Debug mode
make run-debug

# Both caching and debug
make run-cached-debug

# Custom configuration
make run-with FILE=path/to/data.csv CACHE=true DEBUG=true HOST=0.0.0.0 PORT=8080
```

### API Endpoints

- **GET /winners** - Returns the top 3 daily winners
- **GET /health** - Health check endpoint
- **GET /docs** - Interactive API documentation

### Testing the API

Once the server is running, you can test it:

```bash
curl http://127.0.0.1:8000/winners
```

### Example Response

```json
{
  "winners": [
    {
      "rank": 1,
      "name": "AddLife B",
      "percent": 40.74,
      "latest": 38
    },
    {
      "rank": 2,
      "name": "NCC",
      "percent": 1.68,
      "latest": 121
    },
    {
      "rank": 3,
      "name": "ABB",
      "percent": 1.37,
      "latest": 222
    }
  ]
}
```

## Testing

```bash
# Run all tests
make test
```

## Development

The project structure:

```
daily_winners/
├── src/
│   ├── main.py              # FastAPI application
│   └── winners_calculator.py # Business logic
├── tests/
│   ├── test_caching.py      # Caching behavior tests
│   └── test_winners_calculator.py # Business logic tests
├── test_data/
│   └── sample_data.csv      # Sample data for testing
├── Makefile                 # Development commands
├── README.md                # Project documentation
└── pyproject.toml           # Project configuration
```

## CSV Data Format

The CSV file should have the following format:

```csv
Date;Kod;Kurs
2017-01-01 12:00:00;ABB;217
2017-01-01 12:00:01;NCC;122
```

- **Date**: Timestamp in "YYYY-MM-DD HH:MM:SS" format
- **Kod**: Stock symbol/code
- **Kurs**: Stock price

## Configuration Options

- `--file-path`: Path to CSV data file (required)
- `--host`: Server host (default: 127.0.0.1)
- `--port`: Server port (default: 8000)
- `--enable-caching`: Enable file-based caching
- `--log-level`: Logging level (DEBUG, INFO, WARNING, ERROR)