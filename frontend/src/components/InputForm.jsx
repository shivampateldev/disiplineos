import React, { useState, useEffect } from 'react';

function InputForm({ onDataChange, error, onboardingMsg, missedYesterday }) {
  const [formData, setFormData] = useState({
    energy_level: 5,
    important_day: false,
    tasks: ['', '', '', '', ''],
  });

  useEffect(() => {
    const dataToSend = {
      ...formData,
      tasks: formData.tasks.filter(task => task.trim() !== '')
    };
    onDataChange(dataToSend);
  }, [formData, onDataChange]);

  const setEnergyLevel = (level) => {
    setFormData(prev => ({ ...prev, energy_level: level }));
  };

  const handleTaskChange = (index, value) => {
    const newTasks = [...formData.tasks];
    newTasks[index] = value;
    setFormData(prev => ({ ...prev, tasks: newTasks }));
  };

  return (
    <div className="input-form">
      {missedYesterday && (
        <div style={{ background: '#fff8e1', padding: '10px', borderRadius: '8px', marginBottom: '15px', textAlign: 'center', fontSize: '14px', border: '1px solid #ffe082' }}>
          "Missed yesterday — that’s fine. Let’s reset today."
        </div>
      )}
      
      {onboardingMsg && (
        <div style={{ background: '#e8f5e9', padding: '10px', borderRadius: '8px', marginBottom: '15px', textAlign: 'center', fontSize: '14px', fontWeight: 'bold', color: '#2e7d32' }}>
          ✨ {onboardingMsg}
        </div>
      )}

      <h2 style={{ marginBottom: '20px' }}>How are you showing up today?</h2>
      
      {error && <div className="error-message">{error}</div>}

      <div className="form-group">
        <p style={{ fontSize: '14px', marginBottom: '10px', fontWeight: 'bold' }}>Current Energy:</p>
        <div style={{ display: 'flex', gap: '10px' }}>
          <button 
            type="button" 
            onClick={() => setEnergyLevel(3)} 
            className={`btn-secondary ${formData.energy_level === 3 ? 'active' : ''}`}
            style={{ flex: 1, padding: '15px', border: formData.energy_level === 3 ? '2px solid #333' : '1px solid #ddd', background: formData.energy_level === 3 ? '#f5f5f5' : '#fff' }}
          >
            😴 Low
          </button>
          <button 
            type="button" 
            onClick={() => setEnergyLevel(6)} 
            className={`btn-secondary ${formData.energy_level === 6 ? 'active' : ''}`}
            style={{ flex: 1, padding: '15px', border: formData.energy_level === 6 ? '2px solid #333' : '1px solid #ddd', background: formData.energy_level === 6 ? '#f5f5f5' : '#fff' }}
          >
            😐 Med
          </button>
          <button 
            type="button" 
            onClick={() => setEnergyLevel(9)} 
            className={`btn-secondary ${formData.energy_level === 9 ? 'active' : ''}`}
            style={{ flex: 1, padding: '15px', border: formData.energy_level === 9 ? '2px solid #333' : '1px solid #ddd', background: formData.energy_level === 9 ? '#f5f5f5' : '#fff' }}
          >
            ⚡ High
          </button>
        </div>
      </div>

      <div className="form-group" style={{ display: 'flex', alignItems: 'center', gap: '12px', marginTop: '20px' }}>
        <input 
          type="checkbox" 
          id="important_day"
          checked={formData.important_day} 
          onChange={(e) => setFormData(prev => ({...prev, important_day: e.target.checked}))}
          style={{ width: '20px', height: '20px' }}
        />
        <label htmlFor="important_day" style={{ fontSize: '16px', fontWeight: 'bold' }}>This is an important day</label>
      </div>

      <div className="form-group" style={{ marginTop: '25px' }}>
        <p style={{ fontSize: '14px', marginBottom: '10px', fontWeight: 'bold' }}>Top 3–5 Tasks:</p>
        {formData.tasks.map((task, index) => (
          <input
            key={index}
            type="text"
            placeholder={`Task ${index + 1}`}
            value={task}
            onChange={(e) => handleTaskChange(index, e.target.value)}
            style={{ width: '100%', padding: '12px', marginBottom: '8px', borderRadius: '8px', border: '1px solid #ddd' }}
          />
        ))}
      </div>
    </div>
  );
}

export default InputForm;
