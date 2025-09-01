
from typing import List
import os
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from dotenv import load_dotenv
from supabase import create_client, Client
from classes import Player, PlayerStats, SalaryPrediction, Team
from model import NHLSalaryPredictor
import joblib

# Load environment variables from .env file
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
MODEL_PATH = "nhl_salary_predictor.pkl"

# Initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Initialize FastAPI app
app = FastAPI(
    title="NHL Salary Predictor API",
    description="API for predicting NHL player salaries based on performance statistics",
    version="1.0.0"
)

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = joblib.load(MODEL_PATH)

def fetch_player(player_id: str):
    """Fetch player data from Supabase"""
    response = supabase.table("stats").select("*").eq("id", player_id).single().execute()
    return response.data

@app.get("/")
async def root():
    return {"message": "NHL Salary Predictor API", "version": "1.0.0"}

@app.get("/api/players", response_model=List[Player])
async def get_players():
    """Get all available players"""
    response = supabase.table('players').select('*').order('name').execute() 
    return response.data

@app.get("/api/players/{player_id}", response_model=PlayerStats)
async def get_player(player_id: str):
    """Get a specific player by ID"""
    return fetch_player(player_id)

@app.get("/api/teams/{team_id}", response_model=Team)
async def get_team(team_id: str):
    """Get a specific team by ID"""
    response = supabase.table("teams").select("*").eq("id", team_id).single().execute()
    return response.data

@app.get("/api/players/{player_id}/salary", response_model=SalaryPrediction)
async def get_player_analytics(player_id: str):
    stats = fetch_player(player_id)
    regular_salary = int(round(model.predict_salary(stats, False)))
    elite_salary = int(round(model.predict_salary(stats, True)))

    res = {
        "current_salary": stats["salary"],
        "base_salary" : regular_salary,
        "elite_salary" : elite_salary
    }

    return res

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": model is not None,
        "model_file_exists": os.path.exists(MODEL_PATH)
    }

if __name__ == "__main__":
    # Use import string for app to support reload
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
