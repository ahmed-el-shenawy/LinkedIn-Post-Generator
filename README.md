# LinkedIn Post Generator - Multi-Agent System

Production-ready FastAPI service that uses CrewAI multi-agent system to generate and post LinkedIn content.

## Architecture

**4 Specialized Agents:**
1. **Content Research Specialist** - Researches topics and gathers context
2. **LinkedIn Content Writer** - Writes engaging posts based on research
3. **Content Editor** - Reviews and polishes the content
4. **LinkedIn Publisher** - Formats and optionally posts to LinkedIn

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your credentials
```

**Required:**
- `GROQ_API_KEY` - Your Grpq API key for llm
- `GROQ_MODEL` - Your llm model name that follow the openai api standard

**Optional (for auto-posting):**
- `LINKEDIN_ACCESS_TOKEN` - LinkedIn API access token
- `LINKEDIN_PERSON_ID` - Your LinkedIn person ID

### 3. Run the Service

**Local:**
```bash
uvicorn main:app --reload
```

**Docker:**
```bash
docker build -t linkedin-post-generator .
docker run -p 8000:8000 --env-file .env linkedin-post-generator
```

## API Usage

### Generate Post (without auto-posting)
```bash
curl -X POST "http://localhost:8000/generate-post" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "The importance of continuous learning in tech",
    "tone": "professional",
    "include_hashtags": true,
    "auto_post": false
  }'
```

### Generate and Auto-Post
```bash
curl -X POST "http://localhost:8000/generate-post" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "How AI is transforming software development",
    "tone": "inspiring",
    "include_hashtags": true,
    "auto_post": true
  }'
```

### Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| description | string | Yes | - | Brief description of the post (10-500 chars) |
| tone | enum | No | professional | Tone: professional, casual, inspiring, educational |
| include_hashtags | boolean | No | true | Include hashtags in the post |
| auto_post | boolean | No | false | Automatically post to LinkedIn |

### Response

```json
{
  "success": true,
  "post_content": "The generated LinkedIn post content...",
  "post_id": "urn:li:share:1234567890",
  "message": "Post generated successfully and posted to LinkedIn"
}
```

## LinkedIn API Setup (for auto-posting)

1. Create a LinkedIn App at https://www.linkedin.com/developers/apps
2. Request `w_member_social` permission
3. Get OAuth 2.0 access token
4. Find your Person ID using 
```bash
`curl -X GET "https://api.linkedin.com/v2/userinfo"   -H "Authorization: Bearer <LINKEDIN_ACCESS_TOKEN>` endpoint
```
5. Add credentials to `.env` file

## Production Considerations

- **Rate Limiting**: Implement rate limiting for the API endpoint
- **Monitoring**: Add application monitoring (e.g., Sentry, DataDog)
- **Logging**: Logs are configured; integrate with log aggregation service
- **Caching**: Consider caching generated posts for similar descriptions
- **Queue System**: For high volume, add Celery/RabbitMQ for async processing
- **Security**: Use API keys or JWT for authentication
- **Secrets Management**: Use vault services for production credentials

## File Structure

```
.
├── main.py              # FastAPI application
├── agents.py            # CrewAI multi-agent system
├── tools.py             # LinkedIn posting tool
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variables template
├── Dockerfile           # Container configuration
└── README.md            # Documentation
```

## Health Check

```bash
curl http://localhost:8000/health
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc