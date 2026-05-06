import React, { useState, useEffect } from 'react';

const WakeUpScreen = ({ onConfirm }) => {
  const [answer, setAnswer] = useState('');
  const [question, setQuestion] = useState('...');
  const [error, setError] = useState(false);

  useEffect(() => {
    fetch('http://localhost:8000/wake_up/status')
      .then(res => res.json())
      .then(data => setQuestion(data.question));
  }, []);

  const handleWakeUp = async () => {
    try {
      const res = await fetch(`http://localhost:8000/wake_up?answer=${answer}`, { method: 'POST' });
      if (res.ok) {
        onConfirm();
      } else {
        setError(true);
        setAnswer('');
        setTimeout(() => setError(false), 2000);
      }
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div style={{ position: 'fixed', top: 0, left: 0, width: '100%', height: '100%', background: '#fff', zIndex: 1000, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center' }}>
      <div style={{ maxWidth: '400px', padding: '20px' }}>
        <div style={{ fontSize: '14px', fontWeight: 'bold', color: '#1a73e8', marginBottom: '10px' }}>WAKE-UP ACTIVATION</div>
        <h1 style={{ fontSize: '32px', margin: '0 0 20px 0' }}>Solve to Start</h1>
        <p style={{ color: '#666', marginBottom: '30px', lineHeight: '1.5' }}>Static codes are too easy. Solve this quick logic step to prove your brain is online.</p>
        
        <div style={{ fontSize: '32px', fontWeight: 'bold', background: '#f5f5f5', padding: '30px', borderRadius: '12px', marginBottom: '20px', border: error ? '2px solid #ff5252' : '2px solid #eee' }}>
          {question} = ?
        </div>

        <input 
          type="number" 
          value={answer}
          onChange={e => setAnswer(e.target.value)}
          placeholder="RESULT"
          onKeyDown={e => e.key === 'Enter' && handleWakeUp()}
          style={{ width: '100%', padding: '15px', textAlign: 'center', fontSize: '24px', border: '1px solid #ddd', borderRadius: '12px', marginBottom: '20px' }}
        />
        
        <button 
          onClick={handleWakeUp}
          disabled={!answer}
          style={{ width: '100%', padding: '20px', background: answer ? '#333' : '#ccc', color: '#fff', border: 'none', borderRadius: '12px', fontSize: '18px', fontWeight: 'bold', cursor: 'pointer', boxShadow: '0 10px 20px rgba(0,0,0,0.1)' }}
        >
          ACTIVATE DAY
        </button>
        
        <div style={{ marginTop: '30px', fontSize: '12px', color: '#999' }}>
          Note: This ensures you are not just autopilot-tapping.
        </div>
      </div>
    </div>
  );
};

export default WakeUpScreen;
