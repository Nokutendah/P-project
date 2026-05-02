# KPRIET School Management System

A Flask-based school management portal branded for **KPRIET**.

## Features
- Branded Login Page (KPRIET theme)
- Dashboard with Analytics
- Student & Teacher Management
- Attendance Tracking
- Grade Entry & Report Cards

## How to Deploy to Vercel

1. **Install Vercel CLI**:
   ```bash
   npm install -g vercel
   ```

2. **Login to Vercel**:
   ```bash
   vercel login
   ```

3. **Option A: Manual Deploy (Vercel CLI)**:
   Run the following command inside this folder:
   ```bash
   vercel
   ```
   Follow the prompts. Vercel will detect the `vercel.json` and `requirements.txt` and deploy the app.

4. **Option B: Import from GitHub (Recommended)**:
   - Create a new repository on GitHub.
   - Upload all files from this folder to your repository.
   - Go to [Vercel Dashboard](https://vercel.com/dashboard).
   - Click **"New Project"** and select your GitHub repository.
   - Vercel will automatically configure the build settings based on `vercel.json`.
   - Click **"Deploy"**.

### Important Note on Database (SQLite)
This project uses **SQLite** (`school.db`), which is a file-based database. 

- **If you upload `school.db` to GitHub**: Vercel will deploy the app with your seeded demo data (the 48 students).
- **Persistence Issue**: Because Vercel uses "Serverless Functions," any new data you add (like marking today's attendance) will be **deleted** when the server sleeps or restarts.
- **Solution**: For a real app, you should use a hosted database like **Supabase (PostgreSQL)** or **Vercel Postgres**. You would then update the `SQLALCHEMY_DATABASE_URI` in `config.py` to point to the online database.

## Local Development
1. Install dependencies: `pip install -r requirements.txt`
2. Run the app: `python app.py`
3. Access at: `http://127.0.0.1:5000`
