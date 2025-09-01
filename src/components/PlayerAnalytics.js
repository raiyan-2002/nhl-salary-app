import React, { useState, useEffect } from 'react';

const API_BASE = 'http://localhost:8000/api';

const PlayerStats = ({ player }) => {
  const [stats, setStats] = useState(null);
  const [salary, setSalary] = useState(null);
  const [team, setTeam] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        setLoading(true);
        setError(null);

        const response_stats = await fetch(`${API_BASE}/players/${player.id}`);
        const data = await response_stats.json();

        const response_salary = await fetch(`${API_BASE}/players/${player.id}/salary`);
        const salary_data = await response_salary.json();

        const response_team = await fetch(`${API_BASE}/teams/${player.team}`);
        const team_data = await response_team.json();

        setStats(data);
        setSalary(salary_data);
        setTeam(team_data);
        setLoading(false);
      } catch (err) {
        setError('Failed to load player stats');
        setLoading(false);
      }
    };

    if (player) {
      fetchStats();
    }
  }, [player]);

  if (loading) {
    return (
      <div className="player-stats">
        <div className="loading">Loading player stats...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="player-stats">
        <div className="error">{error}</div>
      </div>
    );
  }

  if (!stats) {
    return null;
  }

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(amount);
  };

  return (
    <div className="player-stats">
      <h2>Player Stats - {player.name}</h2>

      <div className="player-info">
        <div className="info-card">
          <h3>Player Information</h3>
          <div className="stat-item">
            <span className="stat-label">Name:</span>
            <span className="stat-value">{player.name}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Number:</span>
            <span className="stat-value">#{player.number}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Team:</span>
            <span className="stat-value">{team.name}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Position:</span>
            <span className="stat-value">{player.position}</span>
          </div>
        </div>

        <div className="info-card">
          <h3>Base Statistics</h3>
          <div className="stat-item">
            <span className="stat-label">Games Played:</span>
            <span className="stat-value">{stats.games_played}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Goals:</span>
            <span className="stat-value">{stats.goals}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Assists:</span>
            <span className="stat-value">{stats.assists}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Points:</span>
            <span className="stat-value">{stats.points}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Points Per Game:</span>
            <span className="stat-value">{(stats.points / stats.games_played).toFixed(2)}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Hits:</span>
            <span className="stat-value">{stats.hits}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Takeaways:</span>
            <span className="stat-value">{stats.takeaways}</span>
          </div>
        </div>

        <div className="info-card">
          <h3>Advanced Statistics</h3>
          <div className="stat-item">
            <span className="stat-label">Expected Goal Share:</span>
            <span className="stat-value">{parseInt((stats.OnIce_F_xGoals / (stats.OnIce_F_xGoals + stats.OnIce_A_xGoals + 0.01)).toFixed(2) * 100)} %</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Expected Goal Differential:</span>
            <span className="stat-value">{(stats.OnIce_F_xGoals - stats.OnIce_A_xGoals).toFixed(2)}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">On Ice Goal Differential:</span>
            <span className="stat-value">{stats.OnIce_F_goals - stats.OnIce_A_goals}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Expected Goals Impact:</span>
            <span className="stat-value">{(stats.onIce_x_goal_percentage - stats.offIce_x_goal_percentage).toFixed(2)}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Individual Expected Goals For:</span>
            <span className="stat-value">{(stats.I_F_lowDangerxGoals + stats.I_F_mediumDangerxGoals + stats.I_F_highDangerxGoals).toFixed(2)}</span>
          </div>
          <div className="stat-item">
            <span className="stat-label">Penalty Minute Differential:</span>
            <span className="stat-value">{stats.penalityMinutesDrawn - stats.penalityMinutes}</span>
          </div>
        </div>
      </div>

      <div className="salary-prediction">
        <h3>Current Salary</h3>
        <p className="predicted-salary">
          {formatCurrency(salary.current_salary)}
        </p>
        <br />
        <h3>Projected Base Salary</h3>
        <p className="predicted-salary">
          {formatCurrency(salary.base_salary)}
        </p>
        <br />
        <h3>Projected Elite Salary</h3>
        <p className="predicted-salary">
          {formatCurrency(salary.elite_salary)}
        </p>
      </div>
    </div>
  );
};

export default PlayerStats;
