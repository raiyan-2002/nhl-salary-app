import React, { useState, useEffect } from 'react';
import CustomPlayerDropdown from './CustomPlayerDropdown';

const API_BASE = 'http://localhost:8000/api';

const PlayerSelector = ({ onPlayerSelect, selectedPlayer }) => {
  const [players, setPlayers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchPlayers = async () => {
      try {
        setLoading(true);

        const response = await fetch(`${API_BASE}/players`);
        const data = await response.json();

        setPlayers(data);
        setLoading(false);
      } catch (err) {
        setError('Failed to load players');
        setLoading(false);
      }
    };

    fetchPlayers();
  }, []);

  const handlePlayerSelect = (player) => {
    onPlayerSelect(player);
  };

  if (loading) {
    return (
      <div className="player-selector">
        <div className="loading">Loading players...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="player-selector">
        <div className="error">{error}</div>
      </div>
    );
  }

  return (
    <div className="player-selector">
      <h2>Select an NHL Player</h2>
      <CustomPlayerDropdown
        players={players}
        selectedPlayer={selectedPlayer}
        onSelect={handlePlayerSelect}
      />
    </div>
  );
};

export default PlayerSelector;
