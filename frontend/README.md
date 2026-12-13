# AutoML Studio Frontend

Next.js 16 frontend for AutoML Studio.

## Local development

```bash
npm install
cp .env.example .env.local
npm run dev
```

Set `NEXT_PUBLIC_API_URL` to the running FastAPI backend URL. The default local backend is `http://localhost:8000`.

## Vercel deployment

1. Push the repository to GitHub.
2. Import the repository into Vercel.
3. Set the Vercel **Root Directory** to `frontend`.
4. Add `NEXT_PUBLIC_API_URL` with the public URL of the deployed FastAPI backend.
5. Deploy.
