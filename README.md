# 🍔 FoodieDesk Help Desk

An AI help desk assistant for a food delivery service, built with **LangGraph**, **FastAPI** and **Groq**, and deployed on **Vercel**. Customers send a message and the agent replies, for example by asking for an order ID and tracking the order.

**Live API docs:** https://foodiedesk-help-desk.vercel.app/docs

## Tech Stack

- [LangGraph](https://langchain-ai.github.io/langgraph/) for the agent workflow (state, nodes, edges)
- [Groq](https://groq.com/) for fast LLM inference
- [FastAPI](https://fastapi.tiangolo.com/) for the REST API
- [Vercel](https://vercel.com/) for serverless hosting

## Project Structure

```
help_desk/
├── api/
│   └── index.py        # FastAPI app (Vercel entry point)
├── help_desk.py        # LangGraph agent
├── langgraph.json      # LangGraph dev server config
├── requirements.txt    # Python dependencies
└── .gitignore
```

## API

### `POST /api/ask`

**Request**

```json
{ "message": "Where is order FD-2041?" }
```

**Response**

```json
{ "reply": "..." }
```

**Example**

```bash
curl -X POST https://foodiedesk-help-desk.vercel.app/api/ask \
  -H "Content-Type: application/json" \
  -d '{"message": "Where is order FD-2041?"}'
```

You can also try it in the browser at `/docs` (Swagger UI): open **POST /api/ask**, click **Try it out**, then **Execute**.

## Run Locally

1. Clone the repo:
   ```bash
   git clone https://github.com/singhnupurvns/foodiedesk-help-desk.git
   cd foodiedesk-help-desk
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Get a free API key from [console.groq.com](https://console.groq.com) and set it:
   ```bash
   # macOS / Linux / Git Bash
   export GROQ_API_KEY="your_key_here"

   # Windows PowerShell
   $env:GROQ_API_KEY="your_key_here"
   ```

4. Start the API:
   ```bash
   uvicorn api.index:app --reload
   ```

5. Open http://localhost:8000/docs

## Deploy to Vercel

1. Install the CLI: `npm install -g vercel`
2. Log in and link the project: `vercel login` then `vercel link`
3. Add your key in the Vercel dashboard (**Settings → Environment Variables**) as `GROQ_API_KEY`
4. Deploy: `vercel --prod`

> ⚠️ Never commit your `.env` file or API keys. They are listed in `.gitignore`.

## Notes

- Each request is stateless on Vercel's serverless functions, so include all the details (such as the order ID) in a single message.

## Author

Built by [Nupur Singh](https://github.com/singhnupurvns) while learning LangGraph.
