# Keyword Rank Checker API

A FastAPI-based service that checks the Google search ranking of a website for a given keyword.

## Features

- Check a website's position for a specific keyword on Google search results
- Support for different countries and languages
- Simple RESTful API
- Rate limiting (to be implemented)
- API key authentication (to be implemented)

## Setup

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the project root and add any required environment variables

## Running the API

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the API is running, you can access:

- Interactive API docs: `http://localhost:8000/docs`
- Alternative API docs: `http://localhost:8000/redoc`

## Endpoints

### Check Ranking

```
POST /check-rank
```

**Request Body:**

```json
{
  "keyword": "best seo tools",
  "website": "example.com",
  "country": "us",
  "language": "en"
}
```

**Response:**

```json
{
  "keyword": "best seo tools",
  "website": "example.com",
  "position": 3,
  "status": "success"
}
```

## Development

### Project Structure

```
keyword-rank-checker/
├── app/
│   ├── __init__.py
│   └── main.py          # Main FastAPI application
├── .env                 # Environment variables
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

### Testing

To run tests:

```bash
pytest
```

## License

MIT
