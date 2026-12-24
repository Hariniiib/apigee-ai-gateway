# Enterprise AI API Gateway | Google Apigee X, FastAPI & LLM Integration

A security-focused AI API Gateway project designed to demonstrate enterprise API management concepts, secure access control, traffic governance, and multi-provider Large Language Model (LLM) integration.

Built with **Google Apigee X, Python, FastAPI, Docker, and JavaScript**, the project combines API gateway policy configurations with a lightweight backend supporting multiple LLM provider integrations.

## Project Overview

The gateway is designed to act as a centralized entry point between client applications and AI backend services.

It provides configurations for multiple authentication mechanisms, traffic management, request validation, and request/response transformation while keeping backend credentials separate from client-facing requests.

### Architecture

```text
                 Client Application
                         |
                         v
                Google Apigee X
                         |
          +--------------+--------------+
          |              |              |
       OAuth 2.0      API Key          JWT
          |              |              |
          +--------------+--------------+
                         |
                  Traffic Control
                         |
              +----------+----------+
              |                     |
          Spike Arrest          Quota Limit
              |                     |
              +----------+----------+
                         |
                Request Validation
                         |
               Request Transformation
                         |
                         v
                  FastAPI Backend
                         |
             +-----------+-----------+
             |           |           |
           Gemini    Custom API   Mock Provider
             |           |           |
             +-----------+-----------+
                         |
                 Response Processing
                         |
                  Client Response
```

*Architecture represents the intended deployment design. Apigee X and Google Cloud deployment have not yet been executed.*

## Key Features

### 1. API Security and Authentication

The project includes Apigee policy configurations for three authentication approaches:

- **OAuth 2.0:** Access-token verification for protected API access.
- **API Key:** API key validation for partner-facing endpoints.
- **JWT:** JSON Web Token verification using HMAC-based signing.

Additional security configurations include:

- Backend credential injection through Apigee.
- Removal of client-facing authentication headers before forwarding requests.
- Encrypted Key Value Map (KVM) configurations for backend credentials and JWT secrets.
- Backend-side API key validation to restrict direct unauthorized access.

### 2. API Traffic Management

Apigee policy configurations demonstrate:

- Spike Arrest for controlling sudden traffic bursts.
- Quota enforcement for limiting API consumption.
- Per-caller traffic control.
- HTTP error handling for invalid requests and unsupported paths.

Configured example limits:

| Policy | Configuration |
|---|---|
| Spike Arrest | 30 requests/minute |
| Quota | 20 requests/hour |

### 3. Request and Response Transformation

JavaScript policies demonstrate how API gateway transformations can:

- Validate incoming JSON payloads.
- Extract and normalize request parameters.
- Transform client requests into backend-compatible formats.
- Process backend responses into a consistent API response structure.
- Handle invalid requests through structured error responses.

### 4. Multi-Provider LLM Backend

The FastAPI backend supports a provider-based integration design.

| Provider | Purpose |
|---|---|
| Mock | Local testing without external API credentials |
| Gemini | Google Gemini integration |
| Custom | Integration with a configurable external LLM service |

The mock provider allows the backend workflow to be tested without incurring external API costs.

## Technology Stack

| Category | Technologies |
|---|---|
| API Management | Google Apigee X |
| Backend | Python, FastAPI |
| Programming Languages | Python, JavaScript |
| Authentication | OAuth 2.0, API Key, JWT |
| Gateway Policies | VerifyJWT, VerifyAPIKey, OAuthV2, Quota, SpikeArrest |
| API Integration | REST APIs, JSON |
| Containerization | Docker, Docker Compose |
| API Documentation | OpenAPI, Swagger UI |
| API Testing | Postman, Python |
| Version Control | Git, GitHub |
| CI/CD | GitHub Actions |

## Project Structure

```text
apigee-ai-gateway/
│
├── apigee/
│   ├── ai-gateway/
│   │   └── apiproxy/
│   │       ├── policies/
│   │       ├── proxies/
│   │       ├── resources/
│   │       └── targets/
│   │
│   └── ai-oauth/
│       └── apiproxy/
│           ├── policies/
│           └── proxies/
│
├── backend/
│   ├── app/
│   │   └── main.py
│   ├── tests/
│   │   └── test_api.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── docs/
│   └── openapi.yaml
│
├── postman/
│   └── ai-gateway.postman_collection.json
│
├── scripts/
│   ├── deploy.py
│   ├── make_jwt.py
│   └── test_client.py
│
├── .github/
│   └── workflows/
│       └── ci-cd.yml
│
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## Run Locally

The FastAPI backend can be executed locally using Docker without requiring a Google Cloud account or an Apigee subscription.

### Prerequisites

- Python 3.10+
- Docker Desktop
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/Hariniiib/apigee-ai-gateway.git
cd apigee-ai-gateway
```

### Step 2: Start the backend

```bash
docker compose up --build -d
```

### Step 3: Test the API

```bash
python scripts/test_client.py local
```

The test client supports local mock and custom provider testing. Gemini requires a valid API key.

### Step 4: Access API documentation

Open the following URL in your browser:

http://localhost:8080/docs

### Step 5: Check backend health

```http
GET http://localhost:8080/health
```

Expected response:

```json
{
  "status": "ok"
}
```

### Gemini Configuration

To use Gemini, create a local `.env` file based on `.env.example` and configure your API key.

```env
BACKEND_KEY=local-dev-key
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
GEMINI_MODEL=gemini-3.8-flash
```

Restart the backend:

```bash
docker compose up -d
```

**Security:** Never commit `.env`, API keys, JWT secrets, or other credentials to GitHub.

## Testing and Validation

The following backend functionality has been tested locally:

| Test | Result |
|---|---|
| Backend health endpoint | Passed |
| Direct backend access protection | Passed |
| Mock provider | Passed |
| Custom provider | Passed |
| Invalid provider handling | Passed |
| Docker-based backend startup | Passed |
| Swagger API documentation | Verified |

Gemini integration requires an API key.

**Important:** Local backend testing does not establish that Apigee policies or Google Cloud deployment work at runtime. Those require deployment to an Apigee environment and separate integration testing.

## Postman API Testing

A Postman collection is included:

`postman/ai-gateway.postman_collection.json`

It provides a starting point for testing gateway API operations.

The project also includes:

- JWT generation utility.
- API authentication examples.
- Request and response testing.
- Gateway endpoint configurations.

## CI/CD

GitHub Actions workflow is included under:

`.github/workflows/ci-cd.yml`

The workflow is designed to support automated testing and Docker image builds.

Cloud deployment is configured as a separate manual workflow requiring appropriate Google Cloud credentials and Workload Identity Federation configuration.

## Deployment Architecture

The intended cloud deployment uses:

- Google Apigee X for API management.
- Google Cloud Run for hosting the FastAPI backend.
- Google Gemini or external LLM services for AI inference.
- Apigee encrypted KVM for gateway secrets.

The repository includes deployment automation in:

`scripts/deploy.py`

**Deployment status:** Cloud deployment has not been performed. The deployment script and Apigee configurations are provided as implementation artifacts and require validation in a provisioned Apigee X environment. Cloud deployment may incur charges.

## Monitoring and Observability

The planned cloud deployment supports monitoring through:

- Apigee Analytics for API traffic, errors, and latency.
- Apigee Debug sessions for policy-level troubleshooting.
- Cloud Run logs for backend request processing.
- Request IDs for tracing API requests.

## Engineering Concepts Demonstrated

This project explores practical API management and backend engineering concepts:

1. API gateway architecture and centralized API access.
2. Authentication and authorization mechanisms.
3. API traffic management using quotas and spike arrest.
4. Secure backend credential handling.
5. API request validation and transformation.
6. REST API development using FastAPI.
7. Docker-based application deployment.
8. Multi-provider LLM integration.
9. Automated testing and CI/CD workflow design.

## Future Enhancements

- Deploy and validate the gateway on Apigee X.
- Integrate Google Cloud Secret Manager.
- Implement token-based LLM usage tracking.
- Add centralized logging and monitoring.
- Introduce semantic caching for repeated AI requests.
- Integrate Google Model Armor.
- Add automated Apigee policy integration tests.
- Implement more advanced AI gateway governance features.

## Author

Harini B

B.Tech Computer Science Graduate | 2026

GitHub: https://github.com/Hariniiib

LinkedIn: https://linkedin.com/in/hariniiib96

---

*Developed as a hands-on project to explore enterprise API management, secure API gateway design, backend engineering, and AI service integration.*
