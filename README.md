# NHL Salary Projections

## Project Overview

This application predicts the market value of NHL players based on their 2024-25 regular season statistics using a Random Forest machine learning model. The project consists of a React frontend and a Python FastAPI backend with scikit-learn for model training and predictions.

## Tech Stack

- **Frontend:** React, JavaScript
- **Backend:** Python, FastAPI
- **Model:** Python, scikit-learn (Random Forest)

## Running the Project Locally

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Frontend

```bash
npm install
npm start
```

## Environment Configuration

Create a `.env` file in the `backend/` directory with the following format:

```
ENV=development
DEBUG=True
HOST=0.0.0.0
PORT=8000
SUPABASE_URL=
SUPABASE_KEY=
```

**Note:** The `SUPABASE_URL` and `SUPABASE_KEY` can be accessed with permission.
