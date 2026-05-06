import React, { useState } from 'react';

const QuickStartFlow = ({ onComplete }) => {
  const [tasks, setTasks] = useState(['', '', '']);
  const [energy, setEnergy] = useState('steady');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/quick_start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          tasks: tasks.filter(t => t.trim() !== ''),
          energy_level: energy
        })
      });
      const data = await response.json();
      onComplete(data);
    } catch (e) {
      console.error(e);
      alert("System sync failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '40px', maxWidth: '450px', margin: '60px auto', background: '#fff', borderRadius: '20px', boxShadow: '0 20px 40px rgba(0,0,0,0.08)' }}>
      <div style={{ textAlign: 'center', marginBottom: '30px' }}>
        <h2 style={{ margin: '0 0 10px 0', fontSize: '24px' }}>Quick Start</h2>
        <p style={{ color: '#666', fontSize: '14px' }}>Morning friction detected. System simplified to 1 decision.</p>
      </div>

      <div style={{ marginBottom: '25px' }}>
        <h4 style={{ fontSize: '14px', marginBottom: '12px', color: '#444' }}>1. What are the top 3 priorities?</h4>
        {tasks.map((t, i) => (
          <input 
            key={i}
            placeholder={`Task ${i+1}...`}
            value={t}
            onChange={e => {
              const newTasks = [...tasks];
              newTasks[i] = e.target.value;
              setTasks(newTasks);
            }}
            style={{ width: '100%', padding: '15px', borderRadius: '10px', border: '1px solid #eee', marginBottom: '10px', fontSize: '15px' }}
          />
        ))}
      </div>

      <div style={{ marginBottom: '35px' }}>
        <h4 style={{ fontSize: '14px', marginBottom: '12px', color: '#444' }}>2. Current Energy?</h4>
        <div style={{ display: 'flex', gap: '10px' }}>
          {['recovery', 'steady', 'push'].map(e => (
            <button 
              key={e}
              onClick={() => setEnergy(e)}
              style={{ 
                flex: 1, 
                padding: '12px', 
                borderRadius: '10px', 
                border: '1px solid #eee', 
                background: energy === e ? '#333' : '#fff',
                color: energy === e ? '#fff' : '#666',
                fontWeight: '600',
                cursor: 'pointer',
                transition: 'all 0.2s'
              }}
            >
              {e.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      <button 
        onClick={handleSubmit}
        disabled={loading}
        style={{ 
          width: '100%', 
          padding: '18px', 
          background: '#1a73e8', 
          color: '#fff', 
          border: 'none', 
          borderRadius: '12px', 
          fontWeight: 'bold', 
          fontSize: '16px',
          cursor: 'pointer',
          boxShadow: '0 4px 14px rgba(26, 115, 232, 0.4)'
        }}
      >
        {loading ? 'INITIALIZING...' : 'ACTIVATE SYSTEM'}
      </button>
    </div>
  );
};

export default QuickStartFlow;
