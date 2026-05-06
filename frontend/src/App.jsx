import React, { useState, useEffect } from 'react';
import InputForm from './components/InputForm';
import TimelineView from './components/TimelineView';
import OutputView from './components/OutputView';
import TimetableBuilder from './components/TimetableBuilder';
import WakeUpScreen from './components/WakeUpScreen';
import QuickStartFlow from './components/QuickStartFlow';
import './App.css';

function App() {
  const [timeline, setTimeline] = useState(null);
  const [activePlan, setActivePlan] = useState(null);
  const [context, setContext] = useState(null);
  const [energyLevel, setEnergyLevel] = useState(5);
  const [wakeUpConfirmed, setWakeUpConfirmed] = useState(true); // Default true until check
  const [loading, setLoading] = useState(true);

  const fetchTimeline = async () => {
    try {
      const response = await fetch('http://localhost:8000/plan/timeline');
      if (response.ok) {
        const data = await response.json();
        setTimeline(data);
      }
    } catch (err) {
      console.error('Failed to fetch timeline');
    }
  };

  const fetchContext = async () => {
    try {
      const response = await fetch('http://localhost:8000/plan/current-context');
      if (response.ok) {
        const data = await response.json();
        setContext(data);
      } else {
        setContext(null);
      }
    } catch (err) {
      console.error('Failed to fetch context');
    }
  };

  const fetchWakeUpStatus = async () => {
    try {
      const response = await fetch('http://localhost:8000/wake_up/status');
      if (response.ok) {
        const data = await response.json();
        setWakeUpConfirmed(data.confirmed);
      }
    } catch (err) {
      console.error('Failed to fetch wake up status');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const init = async () => {
      await fetchTimeline();
      await fetchWakeUpStatus();
      await fetchContext();
    };
    init();
    const interval = setInterval(fetchContext, 30000);
    return () => clearInterval(interval);
  }, []);

  const submitPlan = async (formData) => {
    try {
      setEnergyLevel(formData.energy_level);
      const response = await fetch('http://localhost:8000/plan/create_plan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData.tasks.map((name, i) => ({
          id: `t_${i}`,
          name: name,
          priority: 3 + (formData.important_day ? 1 : 0),
          estimated_duration: 45, // default
          flexibility: 'medium'
        }))),
      });
      if (response.ok) {
        const plan = await response.json();
        setActivePlan({ plan }); // OutputView expects result.plan
        fetchTimeline();
      }
    } catch (err) {
      alert('Failed to connect');
    }
  };

  const handleSalvage = async () => {
    try {
      await fetch('http://localhost:8000/recovery/salvage', { method: 'POST' });
      fetchTimeline();
    } catch (e) {
      console.error(e);
    }
  };

  if (loading) return <div style={{ textAlign: 'center', marginTop: '100px' }}>Loading System...</div>;

  // 1. Timetable Requirement
  if (!timeline?.full_timetable && !timeline.onboarding_config.quick_start) {
    return <TimetableBuilder onComplete={fetchTimeline} />;
  }

  // 2. Wake-up Enforcement
  if (!timeline.wake_up_confirmed && timeline.onboarding_config.wake_up_gate) {
    return <WakeUpScreen onConfirm={() => window.location.reload()} />;
  }

  // 3. Quick Start (Phase 13: Reduce decisions to 1)
  if (!activePlan && timeline.onboarding_config.quick_start) {
    return <QuickStartFlow onComplete={fetchTimeline} />;
  }

  return (
    <div className="app-container">
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0 20px', borderBottom: '1px solid #eee', background: '#fff' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
          <h1 style={{ margin: 0, fontSize: '20px' }}>DisciplineOS</h1>
          <div style={{ display: 'flex', gap: '5px' }}>
            {['light', 'normal', 'strict'].map(m => (
              <button 
                key={m}
                onClick={async () => {
                  await fetch('http://localhost:8000/presence/mode', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ mode: m })
                  });
                  fetchTimeline();
                }}
                style={{ 
                  padding: '2px 8px', 
                  fontSize: '9px', 
                  borderRadius: '4px', 
                  border: '1px solid #ddd',
                  background: timeline.presence_config.mode === m ? '#333' : '#fff',
                  color: timeline.presence_config.mode === m ? '#fff' : '#666',
                  cursor: 'pointer',
                  fontWeight: 'bold'
                }}
              >
                {m.toUpperCase()}
              </button>
            ))}
          </div>
        </div>
        <div style={{ display: 'flex', gap: '20px', fontSize: '12px', color: '#666' }}>
          <div>WAKE: {timeline.full_timetable.wake_time}</div>
          <div>SLEEP: {timeline.full_timetable.sleep_time}</div>
        </div>
      </header>

      {!activePlan && context?.current_block?.activity_type === 'work' && !context?.active_task && (
        <div style={{ padding: '10px 20px', background: '#FFF9C4', color: '#827717', textAlign: 'center', fontSize: '12px', fontWeight: 'bold' }}>
          💡 SYSTEM NOTICE: You're in a work block. The first step is the hardest—start the first task now.
        </div>
      )}

      {timeline.recovery_needed && (
        <div style={{ padding: '15px 20px', background: '#333', color: '#fff', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ fontSize: '14px', fontWeight: 'bold' }}>⚠️ SYSTEM DRIFT DETECTED: Recovery sequence recommended.</div>
          <button 
            onClick={handleSalvage}
            style={{ padding: '8px 16px', background: '#fff', color: '#333', border: 'none', borderRadius: '4px', fontWeight: 'bold', cursor: 'pointer', fontSize: '12px' }}
          >
            INSTANT SALVAGE
          </button>
        </div>
      )}

      {timeline.tuning_status && (
        <div style={{ padding: '8px 20px', background: '#f8f9fa', color: '#999', fontSize: '10px', textAlign: 'center', borderTop: '1px solid #eee' }}>
          {timeline.tuning_status}
        </div>
      )}

      <main className="main-content" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '30px', padding: '20px' }}>
        <div className="setup-panel">
          <div className="card">
            <InputForm 
              onDataChange={() => {}} 
              onboardingMsg={timeline?.onboarding_msg}
              missedYesterday={timeline?.missed_yesterday}
            />
            <button 
              className="btn-primary" 
              style={{ width: '100%', padding: '15px', marginTop: '10px', fontSize: '18px' }}
              onClick={() => {
                const tasks = Array.from(document.querySelectorAll('.input-form input[type="text"]')).map(i => i.value).filter(v => v);
                const important = document.getElementById('important_day')?.checked;
                submitPlan({ tasks, energy_level: 6, important_day: important });
              }}
            >
              🚀 Activate Daily Structure
            </button>
          </div>
          
          <div className="card" style={{ marginTop: '20px', padding: '15px' }}>
            <h4 style={{ margin: '0 0 10px 0' }}>Lifestyle Integration</h4>
            <div style={{ display: 'flex', gap: '10px' }}>
              {timeline.full_timetable.preferences.map(p => (
                <span key={p} style={{ background: '#eee', padding: '5px 10px', borderRadius: '4px', fontSize: '10px' }}>{p.toUpperCase()}</span>
              ))}
            </div>
          </div>
        </div>

        <div className="execution-panel">
          {activePlan ? (
            <OutputView 
              result={activePlan} 
              presenceConfig={timeline.presence_config}
              onBack={() => setActivePlan(null)}
            />
          ) : (
            <TimelineView timeline={timeline} />
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
