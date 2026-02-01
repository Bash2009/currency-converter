# Currency Converter

A modern Qt-based currency converter application with historical rate analysis and offline capabilities.

## Features

- **Currency Conversion**: Convert between 160+ world currencies using real-time exchange rates
- **Offline Mode**: Previously retrieved conversion rates are cached for offline use
- **Historical Analysis**: View exchange rate trends between any two currencies over time
- **Visual Graphs**: Display rate changes with interactive charts
- **Statistics**: Get useful statistical insights (highest, lowest, average rates, volatility, etc.)

## Requirements

- Python 3.x
- All modules can be installed in the virtual environment using the command: pip install -r requirements.txt

## API Keys Required

This application uses two APIs that require free API keys:

1. **ExchangeRate-API** (for current conversion rates)

   - Get your key at: https://app.exchangerate-api.com/

2. **ExchangeRate.Host** (for historical time series data)
   - Get your key at: https://exchangerate.host/

## Limitations

- Historical data queries are limited to date ranges of 364 days or less
- Offline mode only works with previously retrieved currency pairs
- API rate limits apply based on your subscription tier

## Usage

1. Install dependencies
2. Add your API keys to the configuration
3. Run the application
4. Select currencies and convert or analyze historical trends

## Note

Exchange rates are cached locally after retrieval, allowing you to perform conversions offline for any currency pairs you've previously looked up.
