# Book Recommendation System

A full-stack web application that provides personalized book recommendations to users. The system combines a modern Next.js frontend with a robust Django backend to deliver an engaging book discovery experience.

## 🚀 Technology Stack

### Frontend
- **Next.js** - React framework with TypeScript support
- **TypeScript** - For type-safe code
- **Tailwind CSS** - For styling (based on configuration files present)

### Backend
- **Django** - Python web framework
- **PostgreSQL** - Database, hosted on Neon (SQLite works for local development)
- **Pipenv** - Python dependency management

## 📋 Prerequisites

- Node.js (v18 or higher)
- Python 3.13
- Pipenv

## 🛠️ Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install Python dependencies:
   ```bash
   pipenv install
   ```

3. Activate the virtual environment:
   ```bash
   pipenv shell
   ```

4. Copy the example settings. With `DATABASE_URL` empty, the app uses a local SQLite file. Set it to a PostgreSQL URL to use PostgreSQL, as the live app does:
   ```bash
   cp .env.example .env
   ```

5. Leave and re-enter `pipenv shell` so it picks up `.env`, then create the tables and load the starter books:
   ```bash
   python manage.py migrate
   python manage.py loaddata books
   ```

   To add the books listed in `backend/books/catalogue.csv` as well, run the command below. Covers, ratings, page counts and most descriptions come from [Open Library](https://openlibrary.org), so it needs the internet and takes about five minutes the first time. It is safe to run again after editing the list.
   ```bash
   python manage.py import_books
   ```

   Then, with the API running, save copies of any new covers for the frontend. Until you do, those covers load from Open Library, which is slow:
   ```bash
   cd ../frontend && NEXT_PUBLIC_API_URL=http://localhost:8000/api npm run covers
   ```

6. Start the Django development server:
   ```bash
   python manage.py runserver
   ```

7. Run the tests:
   ```bash
   python manage.py test
   ```

In production, set `DJANGO_SECRET_KEY` and `DATABASE_URL`, and leave `DJANGO_DEBUG` unset.

To run a command on the live database, put its URL in `LIVE_DATABASE_URL` in `.env` and use `live.sh`, which asks first:
```bash
./live.sh migrate
```

#### Accounts

Readers sign up with an email and password. The site passes `/api/account` and `/api/my-books` requests on to the API (see `frontend/next.config.ts`), so the login cookie belongs to the site's own address. If the site moves to a new address, add it to `CORS_ALLOWED_ORIGINS`.

#### Recommendations

Signed-in readers get books that share genres and authors with the ones they saved. High ratings count more, low ratings steer away from similar books, and rare genres count more than common ones. The scoring is in `backend/library/recommendations.py`. Everyone else sees a random selection.

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install Node.js dependencies:
   ```bash
   npm install
   ```

3. Create a `.env.local` file with necessary environment variables (if not already present)

4. Start the development server:
   ```bash
   npm run dev
   ```

## 🌐 Access the Application

- Frontend: [https://bookstack-cyan.vercel.app/](https://bookstack-cyan.vercel.app/)
- Backend API: [https://bookstack-be.vercel.app/](https://bookstack-be.vercel.app/)

## 📁 Project Structure

```
book-recommendation/
├── frontend/           # Next.js frontend application
│   ├── src/           # Source code
│   ├── public/        # Static files
│   └── types/         # TypeScript type definitions
│
└── backend/           # Django backend application
    ├── books/         # Books app
    └── backend/       # Project configuration
```

## 🤝 Contributing

1. Fork the repository
2. Create a new branch for your feature
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details. 