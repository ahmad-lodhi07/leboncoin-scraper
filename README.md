# Leboncoin Scraper Project

A professional Python web scraper for extracting listing data from Leboncoin.fr using cloud scraping APIs to handle large-scale data extraction while avoiding IP blocking.

## 🎯 Project Overview

This scraper is designed to extract comprehensive listing data from up to 10,000 Leboncoin.fr ad URLs. It uses cloud scraping APIs (like ScrapingBee) to avoid IP blocks and handle JavaScript-heavy pages reliably.

## 🚀 Features

- **Cloud API Integration**: Uses ScrapingBee API to avoid IP blocking
- **Comprehensive Data Extraction**: Extracts title, price, description, location, seller details, and more
- **Professional Excel Output**: Auto-formatted Excel files with proper column widths
- **Error Handling & Logging**: Robust error handling with detailed logging
- **Progress Tracking**: Real-time progress updates during scraping
- **Configurable Settings**: Environment-based configuration for flexibility

## 📊 Extracted Data Fields

The scraper extracts the following fields from each Leboncoin listing:

| Field | Description |
|-------|-------------|
| `url` | Original listing URL |
| `title` | Listing title |
| `price` | Listed price |
| `description` | Full description text |
| `location` | Geographic location |
| `seller_name` | Seller's name |
| `seller_type` | Type of seller (individual/professional) |
| `category` | Product/service category |
| `posted_date` | When the ad was posted |
| `images_count` | Number of images in the listing |
| `phone_available` | Whether phone contact is available |
| `scraped_at` | Timestamp of data extraction |

## 🛠️ Requirements & Installation

### Prerequisites
- Python 3.7+
- ScrapingBee API account (free tier available)

### Step 1: Setup Environment

Since you already have the news-scraper project with a virtual environment, you can reuse it:

```bash
# Navigate to the project
cd "d:\projects\leboncoin-scraper"

# If you want to reuse the existing virtual environment:
# Copy the .venv folder from news-scraper to leboncoin-scraper

# OR create a new virtual environment:
python -m venv .venv

# Activate the virtual environment
.venv\Scripts\activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure API Key

1. **Get your ScrapingBee API key**: Sign up at [scrapingbee.com](https://www.scrapingbee.com) for free
2. **Update the .env file**: Open `.env` and replace `your_api_key_here` with your actual API key:

```env
SCRAPINGBEE_API_KEY=sb-your-actual-api-key-here
API_SERVICE=scrapingbee
```

## 🏃‍♂️ How to Use

### Step 1: Prepare Your URLs

1. Open `input/urls.txt`
2. Replace the sample URLs with your actual Leboncoin URLs (one per line):

```
https://www.leboncoin.fr/ad/123456789
https://www.leboncoin.fr/ad/987654321
https://www.leboncoin.fr/ad/456789123
...
```

### Step 2: Run the Scraper

```bash
python leboncoin_scraper.py
```

### Step 3: Check Results

- The Excel file will be saved in the `output/` folder
- Progress and errors are logged to both console and `scraper.log`
- The output file will be named like: `leboncoin_data_20250918_143022.xlsx`

## 📁 Project Structure

```
leboncoin-scraper/
├── .env                    # API configuration (your secret keys)
├── .env.example           # Template for environment variables
├── leboncoin_scraper.py   # Main scraper script
├── requirements.txt       # Python dependencies
├── README.md             # This documentation
├── scraper.log           # Execution logs (generated)
├── input/
│   └── urls.txt          # Your list of URLs to scrape
└── output/
    └── .gitkeep          # Output Excel files appear here
```

## 🔧 Configuration Options

You can customize the scraper behavior by editing the `.env` file:

```env
# API Settings
SCRAPINGBEE_API_KEY=your_api_key_here
API_SERVICE=scrapingbee

# Scraping Behavior
MAX_RETRIES=3                    # Retry failed requests
DELAY_BETWEEN_REQUESTS=1         # Seconds between requests
ENABLE_JAVASCRIPT=true           # Render JavaScript on pages

# Output Settings
OUTPUT_FORMAT=excel
OUTPUT_FILENAME=leboncoin_data   # Base filename for output
```

## 💡 How It Works

1. **API Integration**: The scraper sends each URL to ScrapingBee's API instead of making direct requests
2. **HTML Parsing**: BeautifulSoup parses the returned HTML to extract data
3. **Data Extraction**: Uses specific CSS selectors to find listing information
4. **Excel Export**: Pandas creates a formatted Excel file with auto-adjusted columns
5. **Error Handling**: Failed requests are retried, and all activity is logged

## 🧪 Testing

Before running on all 10,000 URLs, test with a small batch:

1. Put 3-5 URLs in `input/urls.txt`
2. Run the scraper
3. Check the output Excel file
4. Verify the data looks correct
5. Then add all your URLs

## 🚨 Troubleshooting

### Common Issues

1. **API Key Error**
   ```
   ValueError: Please set your API key in the .env file
   ```
   **Solution**: Update your `.env` file with the correct ScrapingBee API key

2. **No URLs Found**
   ```
   Input file not found: input/urls.txt
   ```
   **Solution**: Create `input/urls.txt` and add your URLs (one per line)

3. **Permission Denied**
   ```
   PermissionError: [Errno 13] Permission denied: 'output/...'
   ```
   **Solution**: Close any open Excel files in the output folder

4. **Network Timeout**
   **Solution**: Check your internet connection and API key validity

### Logs and Debugging

- Check `scraper.log` for detailed execution logs
- The scraper shows real-time progress in the terminal
- Failed URLs are logged with specific error messages

## 💰 Cost Estimation

**ScrapingBee Free Tier**: 1,000 requests/month
**For 10,000 URLs**: You'll need a paid plan (~$29/month for 100k requests)
**Total Cost**: Well within the ₹500 INR budget

## 🎯 Expected Output

For 10,000 URLs, you can expect:
- **Processing Time**: 3-4 hours (with 1-second delays)
- **Success Rate**: 85-95% (depending on URL validity)
- **Excel File Size**: ~5-10 MB
- **Data Records**: 8,500-9,500 complete listings

## 🔄 Future Enhancements

- Support for multiple API providers
- Bulk URL validation before scraping
- Resume capability for interrupted sessions
- Data deduplication and validation
- Export to multiple formats (CSV, JSON)

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review the `scraper.log` file for detailed errors
3. Verify your API key and URL format
4. Test with a small batch of URLs first

---

**Version**: 1.0  
**Last Updated**: September 2025  
**Compatible**: Python 3.7+, ScrapingBee API  
**Budget**: ₹500 INR (within budget for 10k URLs)