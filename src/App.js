import React from 'react';
import './App.css';
import PlayerSelector from './components/PlayerSelector';
import PlayerAnalytics from './components/PlayerAnalytics';
import { useState } from 'react';

function App() {
  const [selectedPlayer, setSelectedPlayer] = useState(null);

  return (
    <div className="App">
      <header className="App-header">
        <h1>NHL Salary Predictor</h1>
        <p>Select a player to view their analytics and projected salary</p>
      </header>
      <main className="App-main">
        <PlayerSelector 
          onPlayerSelect={setSelectedPlayer}
          selectedPlayer={selectedPlayer}
        />
        {selectedPlayer && (
          <PlayerAnalytics player={selectedPlayer} />
        )}
      </main>
    </div>
  );
}

export default App;
