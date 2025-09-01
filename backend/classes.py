from pydantic import BaseModel

# Pydantic models for request/response
class Player(BaseModel):
    id: str
    name: str
    number: int
    team: str
    position: str

class PlayerStats(BaseModel):
    id: str
    games_played: int
    icetime: int
    onIce_x_goal_percentage: float
    offIce_x_goal_percentage: float
    assists: int
    primary_assists: int
    secondary_assists: int
    shots_on_goal: int
    points: int
    goals: int
    hits: int
    takeaways: int
    giveaways: int
    I_F_lowDangerxGoals: float
    I_F_mediumDangerxGoals: float
    I_F_highDangerxGoals: float
    I_F_lowDangerGoals: int
    I_F_mediumDangerGoals: int
    I_F_highDangerGoals: int
    faceoffsWon: int
    faceoffsLost: int
    penalityMinutes: int
    penalityMinutesDrawn: int
    shotsBlockedByPlayer: int
    OnIce_F_xGoals: float
    OnIce_F_goals: int
    OnIce_F_lowDangerxGoals: float
    OnIce_F_mediumDangerxGoals: float
    OnIce_F_highDangerxGoals: float
    OnIce_F_lowDangerGoals: int
    OnIce_F_mediumDangerGoals: int
    OnIce_F_highDangerGoals: int
    OnIce_A_xGoals: float
    OnIce_A_shotsOnGoal: int
    OnIce_A_goals: int
    OnIce_A_lowDangerxGoals: float
    OnIce_A_mediumDangerxGoals: float
    OnIce_A_highDangerxGoals: float
    OnIce_A_lowDangerGoals: int
    OnIce_A_mediumDangerGoals: int
    OnIce_A_highDangerGoals: int
    salary: int

class SalaryPrediction(BaseModel):
    current_salary: int
    base_salary: int
    elite_salary: int

class Team(BaseModel):
    name: str