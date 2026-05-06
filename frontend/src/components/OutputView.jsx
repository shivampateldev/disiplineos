import React, { useState, useEffect } from 'react';

const STOP_REASONS = [
  { id: 'distracted', label: 'Distracted' },
  { id: 'stuck', label: 'Stuck/Friction' },
  { id: 'too_hard', label: 'Overwhelmed' },
  { id: 'lost_interest', label: 'Lost Interest' }
];

const OutputView = ({ result, presenceConfig, onBack }) => {
  const [feedbackSent, setFeedbackSent] = useState(false);
  const [stopReason, setStopReason] = useState(null);
  const [intervention, setIntervention] = useState(null);
  const [reinforcement, setReinforcement] = useState(null);
  const [lastActionTime, setLastActionTime] = useState(Date.now());
  const [inactivityNudge, setInactivityNudge] = useState(null);
  
  const { plan } = result;
  const allTasks = Object.values(plan.block_assignments).flat();
  const activeTaskIndex = allTasks.findIndex(t => !t.completed);
  const activeTask = activeTaskIndex !== -1 ? allTasks[activeTaskIndex] : null;

  useEffect(() => {
    const timer = setInterval(() => {
      const diff = (Date.now() - lastActionTime) / 1000 / 60; // minutes
      
      // Phase 15: Throttling
      if (activeTask && diff >= (presenceConfig?.throttle_minutes || 5) && !inactivityNudge && presenceConfig?.allow_nudge) {
        const msg = "You're already in it—keep going. Small actions build the chain.";
        setInactivityNudge(msg);
        fetch('http://localhost:8000/telemetry/nudge', { method: 'POST' });
      }
    }, 10000);
    return () => clearInterval(timer);
  }, [lastActionTime, activeTask, inactivityNudge, presenceConfig]);

  const resetTimer = () => {
    setLastActionTime(Date.now());
    setInactivityNudge(null);
  };

  const handleFeedback = async (completed, status, reason = 'none', resumed = false) => {
    try {
      const response = await fetch('http://localhost:8000/reflect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          task_completed: completed,
          duration_minutes: 25, // Mock for demo
          stop_reason: reason,
          resumed: resumed,
          followed_plan: true
        })
      });
      
      const data = await response.json();
      if (data.intervention) {
        setIntervention(data.intervention);
      } else {
        setFeedbackSent(true);
        setReinforcement(data.message);
        setIntervention(null);
      }
    } catch (e) {
      console.error(e);
      setFeedbackSent(true);
    }
  };

  const confirmIdentity = async (confirmed) => {
    try {
      await fetch(`http://localhost:8000/confirm_identity?confirmed=${confirmed}`, { method: 'POST' });
      alert("Response recorded. Identity reinforced.");
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div style={{ padding: '20px', maxWidth: '800px', margin: '0 auto' }}>
      <button onClick={onBack} style={{ marginBottom: '20px', padding: '8px 16px', background: '#f0f0f0', border: 'none', borderRadius: '6px', cursor: 'pointer' }}>← Adjust Plan</button>
      
      {plan.adaptation_log?.some(a => a.type === "CHAOTIC MODE") && (
        <div style={{ padding: '15px', background: '#FFF3E0', border: '1px solid #FFE0B2', borderRadius: '8px', marginBottom: '20px', color: '#E65100', fontWeight: 'bold', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span>⚠️</span>
          <span>CHAOTIC MODE ACTIVE: Minimal viable plan generated to protect momentum.</span>
        </div>
      )}

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2 style={{ margin: 0 }}>Daily Execution Plan</h2>
        <div style={{ padding: '4px 12px', background: '#E8F5E9', color: '#2E7D32', borderRadius: '20px', fontSize: '12px', fontWeight: 'bold' }}>
          OPTIMIZED FOR {plan.adaptation_log?.find(a => a.type === "Identity Reinforcement")?.reason.split(": ")[1]?.toUpperCase() || 'STABILITY'}
        </div>
      </div>

      {plan.adaptation_log && plan.adaptation_log.length > 0 && (
        <div style={{ marginBottom: '25px', padding: '15px', background: '#f8f9fa', borderRadius: '10px', borderLeft: '4px solid #333' }}>
          <h4 style={{ margin: '0 0 10px 0', fontSize: '14px', color: '#666' }}>System Intelligence</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {plan.adaptation_log.map((log, i) => (
              <div key={i} style={{ fontSize: '13px' }}>
                <span style={{ fontWeight: 'bold', color: '#333' }}>{log.type}: </span>
                <span style={{ color: '#555' }}>{log.effect}</span>
                <div style={{ fontSize: '11px', color: '#888', marginTop: '2px' }}>{log.reason}</div>
              </div>
            ))}
          </div>
          <div style={{ marginTop: '10px', fontSize: '12px', color: '#1a73e8', fontWeight: '500' }}>
            ✨ Plan adjusted based on your recent pattern
          </div>
        </div>
      )}

      <div style={{ marginBottom: '30px' }}>
        {activeTask ? (
          <div style={{ padding: '30px', background: '#fff', borderRadius: '16px', border: '2px solid #1a73e8', textAlign: 'center', boxShadow: '0 10px 25px rgba(26, 115, 232, 0.1)' }}>
            <div style={{ fontSize: '11px', color: '#1a73e8', fontWeight: 'bold', marginBottom: '10px', letterSpacing: '1px' }}>CURRENT FOCUS</div>
            <h1 style={{ margin: '0 0 10px 0', fontSize: '28px' }}>{activeTask.name}</h1>
            <div style={{ fontSize: '14px', color: '#666' }}>Target Duration: {activeTask.duration} minutes</div>
            
            {inactivityNudge && (
              <div style={{ marginTop: '20px', padding: '12px', background: '#FFF9C4', borderRadius: '8px', color: '#827717', fontSize: '13px', fontWeight: 'bold' }}>
                💡 {inactivityNudge}
              </div>
            )}
          </div>
        ) : (
          <div style={{ padding: '30px', background: '#E8F5E9', borderRadius: '16px', textAlign: 'center', border: '1px solid #C8E6C9' }}>
            <h2 style={{ color: '#2E7D32', margin: 0 }}>All Tasks Complete</h2>
            <p style={{ color: '#388E3C', marginBottom: 0 }}>You've followed through on every commitment today. Identity shift: You are a finisher.</p>
          </div>
        )}
      </div>

      <div style={{ marginTop: '30px', padding: '20px', border: '1px dashed #ccc', borderRadius: '10px', textAlign: 'center' }}>
        <h3 style={{ margin: '0 0 20px 0' }}>Execution Control</h3>
        
        {intervention && (
          <div style={{ padding: '20px', background: '#E3F2FD', borderRadius: '12px', border: '1px solid #BBDEFB', marginBottom: '20px' }}>
            <h4 style={{ margin: '0 0 10px 0', color: '#0D47A1' }}>Intervention: {intervention.type}</h4>
            <p style={{ margin: '0 0 15px 0', fontSize: '15px', color: '#1565C0', lineHeight: '1.4' }}>{intervention.message}</p>
            <div style={{ padding: '10px', background: '#fff', borderRadius: '8px', border: '1px solid #90CAF9' }}>
              <p style={{ fontSize: '14px', marginBottom: '10px' }}>Did that help you resume?</p>
              <div style={{ display: 'flex', gap: '10px', justifyContent: 'center' }}>
                <button onClick={() => { handleFeedback(true, 'yes', 'none', true); resetTimer(); }} style={{ padding: '8px 20px', background: '#4CAF50', color: '#fff', border: 'none', borderRadius: '6px' }}>Yes</button>
                <button onClick={() => { handleFeedback(true, 'yes', 'none', false); resetTimer(); }} style={{ padding: '8px 20px', background: '#f44336', color: '#fff', border: 'none', borderRadius: '6px' }}>No</button>
              </div>
            </div>
          </div>
        )}

        {!feedbackSent && !intervention && activeTask && (
          <div>
            <p style={{ fontSize: '14px', color: '#888', marginBottom: '15px' }}>Progressing through "{activeTask.name}"?</p>
            <div style={{ display: 'flex', gap: '10px' }}>
              <button onClick={() => { handleFeedback(true, 'yes'); resetTimer(); }} style={{ flex: 2, padding: '15px', background: '#4CAF50', color: '#fff', border: 'none', borderRadius: '8px', fontWeight: 'bold' }}>👍 NEXT TASK</button>
              <button onClick={() => { setStopReason('select'); resetTimer(); }} style={{ flex: 1, padding: '15px', background: '#fff', border: '1px solid #ddd', borderRadius: '8px' }}>Stopped?</button>
            </div>
            
            {stopReason === 'select' && (
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginTop: '10px' }}>
                {STOP_REASONS.map(r => (
                  <button key={r.id} onClick={() => handleFeedback(false, 'partial', r.id)} style={{ padding: '10px', fontSize: '12px', background: '#fff', border: '1px solid #eee', borderRadius: '6px' }}>{r.label}</button>
                ))}
              </div>
            )}
          </div>
        )}

        {feedbackSent && (
          <div style={{ marginTop: '20px', padding: '15px', background: '#e8f5e9', borderRadius: '8px', textAlign: 'center', border: '1px solid #c8e6c9' }}>
            <p style={{ color: '#2e7d32', fontWeight: 'bold', margin: '0 0 5px 0' }}>✅ PROGRESS LOGGED</p>
            <p style={{ color: '#388E3C', fontSize: '13px', margin: 0 }}>"{reinforcement}"</p>
          </div>
        )}

        <div style={{ marginTop: '30px', padding: '20px', background: '#F9FAFB', borderRadius: '12px', border: '1px solid #E5E7EB', textAlign: 'center' }}>
          <h4 style={{ margin: '0 0 10px 0', fontSize: '14px', color: '#374151' }}>Did today feel consistent?</h4>
          <div style={{ display: 'flex', gap: '10px', justifyContent: 'center' }}>
            <button onClick={() => confirmIdentity(true)} style={{ padding: '8px 20px', background: '#10B981', color: '#fff', border: 'none', borderRadius: '6px', cursor: 'pointer', fontWeight: '600' }}>Yes</button>
            <button onClick={() => confirmIdentity(false)} style={{ padding: '8px 20px', background: '#EF4444', color: '#fff', border: 'none', borderRadius: '6px', cursor: 'pointer', fontWeight: '600' }}>No</button>
          </div>
        </div>

        <div style={{ marginTop: '20px', textAlign: 'left' }}>
          <h4 style={{ fontSize: '14px', marginBottom: '10px' }}>Behavioral Friction Log</h4>
          <p style={{ fontSize: '12px', color: '#666', marginBottom: '10px' }}>What felt difficult or unnecessary today? Be blunt.</p>
          <textarea 
            placeholder="Type your raw feedback here..."
            style={{ width: '100%', padding: '12px', borderRadius: '8px', border: '1px solid #ddd', minHeight: '80px', fontSize: '13px' }}
            onBlur={(e) => {
              if (e.target.value) {
                fetch('http://localhost:8000/feedback/friction', {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  body: JSON.stringify({ question: 'Behavioral Friction', answer: e.target.value })
                });
                e.target.value = '';
                alert("Raw feedback logged.");
              }
            }}
          />
        </div>
      </div>
    </div>
  );
};

export default OutputView;
