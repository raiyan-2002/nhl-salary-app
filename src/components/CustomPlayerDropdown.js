import React, { useState, useRef, useEffect } from 'react';

function getLogo(teamName) {
  try {
    return require(`../assets/${teamName}.png`);
  } catch {
    return null;
  }
}

const CustomPlayerDropdown = ({ players, selectedPlayer, onSelect }) => {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState('');
  const dropdownRef = useRef(null);

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Fuzzy filter players by name (case-insensitive, partial match)
  const filteredPlayers = players.filter(player =>
    player.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="custom-dropdown" ref={dropdownRef}>
      <button className="dropdown-toggle" onClick={() => setOpen((o) => !o)}>
        {selectedPlayer ? (
          <>
            {getLogo(selectedPlayer.team) && (
              <img src={getLogo(selectedPlayer.team)} alt="logo" className="team-logo" />
            )}
            #{selectedPlayer.number} - {selectedPlayer.name}
          </>
        ) : (
          <span>Select a player...</span>
        )}
        <span className="dropdown-arrow">▼</span>
      </button>
      {open && (
        <div className="dropdown-list">
          <input
            type="text"
            className="dropdown-search"
            placeholder="Search player..."
            value={search}
            onChange={e => setSearch(e.target.value)}
            autoFocus
          />
          <ul className="dropdown-list-inner">
            {filteredPlayers.length === 0 && (
              <li className="dropdown-option dropdown-no-results">No players found</li>
            )}
            {filteredPlayers.map((player) => (
              <li
                key={player.id}
                className="dropdown-option"
                onClick={() => {
                  onSelect(player);
                  setOpen(false);
                  setSearch('');
                }}
              >
                {getLogo(player.team) && (
                  <img src={getLogo(player.team)} alt="logo" className="team-logo" />
                )}
                <span>#{player.number} - {player.name}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};

export default CustomPlayerDropdown;
