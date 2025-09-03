# RapidAPI Deployment Guide

This guide will walk you through the process of deploying the Keyword Rank Checker API to RapidAPI.

## Prerequisites

1. A RapidAPI account (sign up at [RapidAPI](https://rapidapi.com/))
2. A server to host your API (e.g., AWS, Google Cloud, Heroku, etc.)
3. Docker installed on your deployment server

## Step 1: Prepare Your Environment

1. Clone the repository to your deployment server:
   ```bash
   git clone <your-repository-url>
   cd keyword-rank-checker
   ```

2. Create a `.env` file with the following variables:
   ```env
   # API Configuration
   ENABLE_API_KEY_AUTH=false  # Disable for RapidAPI to handle authentication
   
   # RapidAPI Configuration
   RAPIDAPI_PROXY_SECRET=your_rapidapi_proxy_secret
   
   # Rate limiting (requests per minute)
   RATE_LIMIT=60
   
   # Logging
   LOG_LEVEL=INFO
   ```

## Step 2: Build and Run with Docker

1. Build the Docker image:
   ```bash
   docker-compose build
   ```

2. Start the services:
   ```bash
   docker-compose up -d
   ```

3. Verify the service is running:
   ```bash
   curl http://localhost:8000/
   ```

## Step 3: Set Up a Public URL (Required for RapidAPI)

You'll need to expose your API with a public URL. You can use:

1. **Ngrok** (for testing):
   ```bash
   ngrok http 8000
   ```

2. **Production options**:
   - Set up an Nginx/Apache reverse proxy
   - Use a cloud provider's load balancer
   - Use a service like Cloudflare Tunnel

## Step 4: Publish on RapidAPI

1. Go to [RapidAPI Hub](https://rapidapi.com/hub) and click "Add New API"

2. Fill in the API details:
   - **API Name**: Keyword Rank Checker
   - **Base URL**: Your public API URL (e.g., `https://your-api.com`)
   - **Description**: API to check website ranking on Google search results
   - **Category**: SEO
   - **Tags**: seo, ranking, google, search

3. Configure the `/check-rank` endpoint:
   - **Method**: POST
   - **Path**: /check-rank
   - **Description**: Check the ranking of a website for a given keyword
   - **Parameters**:
     - `keyword` (string, required): The search term
     - `website` (string, required): The website URL to check
     - `country` (string, optional): Two-letter country code (default: "us")
     - `language` (string, optional): Language code (default: "en")

4. Set up pricing plans (Free, Basic, Pro, etc.)

5. Configure security:
   - Enable "API Key" authentication
   - Set the header name to `X-RapidAPI-Key`
   - Add your RapidAPI proxy secret to the `.env` file

6. Submit for review

## Step 5: Test Your API on RapidAPI

1. Go to your API's testing console on RapidAPI
2. Select the `/check-rank` endpoint
3. Enter test values and click "Test Endpoint"
4. Verify the response is as expected

## Step 6: Monitor and Maintain

1. Set up monitoring for your API
2. Check logs regularly
3. Update your API as needed

## Troubleshooting

- **API not reachable**: Check your server's firewall and network settings
- **Authentication errors**: Verify your RapidAPI proxy secret matches
- **Rate limiting issues**: Adjust the rate limit in the `.env` file

## Security Considerations

- Keep your RapidAPI proxy secret secure
- Use HTTPS for all API requests
- Regularly update your dependencies
- Monitor for abuse
