// Utility functions for formatting data in the NHL Salary Predictor

export const formatCurrency = (amount) => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 0,
    maximumFractionDigits: 0
  }).format(amount);
};

export const formatPercentage = (value) => {
  return `${parseFloat(value).toFixed(1)}%`;
};

export const formatTimeOnIce = (seconds) => {
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
};

export const calculatePointsPerGame = (points, gamesPlayed) => {
  if (gamesPlayed === 0) return 0;
  return (points / gamesPlayed).toFixed(2);
};

export const calculateGoalsPerGame = (goals, gamesPlayed) => {
  if (gamesPlayed === 0) return 0;
  return (goals / gamesPlayed).toFixed(2);
};

export const calculateAssistsPerGame = (assists, gamesPlayed) => {
  if (gamesPlayed === 0) return 0;
  return (assists / gamesPlayed).toFixed(2);
};

export const getPositionAbbreviation = (position) => {
  const abbreviations = {
    'C': 'Center',
    'LW': 'Left Wing',
    'RW': 'Right Wing',
    'D': 'Defenseman',
    'G': 'Goalie',
  };
  return abbreviations[position] || position;
};

export const formatPlayerName = (firstName, lastName) => {
  return `${firstName} ${lastName}`;
};

export default {
  formatCurrency,
  formatPercentage,
  formatTimeOnIce,
  calculatePointsPerGame,
  calculateGoalsPerGame,
  calculateAssistsPerGame,
  getPositionAbbreviation,
  formatPlayerName
};
