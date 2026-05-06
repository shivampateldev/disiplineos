import React, { useState } from 'react';

const TimetableBuilder = ({ onComplete }) => {
  const [step, setStep] = useState(1);
  const [inputs, setInputs] = useState({
    wake_time: '07:00',
    sleep_time: '23:00',
    fixed_commitments: [],
    work_slots: [{ start: '09:00', end: '12:00' }, { start: '14:00', end: '17:00' }],
    recovery_prefs: ['gym', 'reading']
  });

  const [chatInput, setChatInput] = useState('');

  const handleNext = () => {
    if (step < 4) setStep(step + 1);
    else submitTimetable();
  };

  const handleChatSubmit = async () => {
    try {
      const response = await fetch('http://localhost:8000/timetable/parse', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: chatInput })
      });
      const data = await response.json();
      setInputs({
        ...inputs,
        ...data
      });
      alert("Structure detected and applied to form.");
    } catch (e) {
      console.error(e);
    }
  };

  const submitTimetable = async () => {
    try {
      const response = await fetch('http://localhost:8000/timetable/build', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(inputs)
      });
      const data = await response.json();
      onComplete(data);
    } catch (e) {
      console.error(e);
      alert("Failed to build timetable.");
    }
  };

  return (
    <div style={{ padding: '30px', maxWidth: '500px', margin: '40px auto', background: '#fff', borderRadius: '16px', boxShadow: '0 10px 25px rgba(0,0,0,0.05)' }}>
      <div style={{ marginBottom: '30px', textAlign: 'center' }}>
        <div style={{ padding: '15px', background: '#f5f5f5', borderRadius: '12px', marginBottom: '20px' }}>
          <div style={{ fontSize: '11px', color: '#888', fontWeight: 'bold', marginBottom: '10px' }}>QUICK SETUP (CHAT-DRIVEN)</div>
          <textarea 
            placeholder="e.g. Wake at 7am, work from 9 to 5, gym at 6pm..."
            value={chatInput}
            onChange={e => setChatInput(e.target.value)}
            style={{ width: '100%', height: '60px', padding: '10px', border: '1px solid #ddd', borderRadius: '8px', fontSize: '13px', resize: 'none', marginBottom: '10px' }}
          />
          <button onClick={handleChatSubmit} style={{ width: '100%', padding: '8px', background: '#e0e0e0', border: 'none', borderRadius: '6px', fontSize: '11px', cursor: 'pointer' }}>PARSE STRUCTURE</button>
        </div>

        <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#1a73e8', marginBottom: '8px' }}>STEP {step} OF 4</div>
        <h2 style={{ margin: 0 }}>System Initialization</h2>
        <p style={{ color: '#666', fontSize: '14px' }}>Let's build your foundational structure.</p>
      </div>

      {step === 1 && (
        <div>
          <h4 style={{ marginBottom: '15px' }}>Wake & Sleep Cycle</h4>
          <div style={{ marginBottom: '15px' }}>
            <label style={{ display: 'block', fontSize: '12px', color: '#888', marginBottom: '5px' }}>WAKE TIME</label>
            <input type="time" value={inputs.wake_time} onChange={e => setInputs({...inputs, wake_time: e.target.value})} style={{ width: '100%', padding: '12px', border: '1px solid #ddd', borderRadius: '8px' }} />
          </div>
          <div>
            <label style={{ display: 'block', fontSize: '12px', color: '#888', marginBottom: '5px' }}>SLEEP TIME</label>
            <input type="time" value={inputs.sleep_time} onChange={e => setInputs({...inputs, sleep_time: e.target.value})} style={{ width: '100%', padding: '12px', border: '1px solid #ddd', borderRadius: '8px' }} />
          </div>
        </div>
      )}

      {step === 2 && (
        <div>
          <h4 style={{ marginBottom: '15px' }}>Work Capacity</h4>
          <p style={{ fontSize: '12px', color: '#888', marginBottom: '15px' }}>Define your primary focus windows.</p>
          {inputs.work_slots.map((slot, i) => (
            <div key={i} style={{ display: 'flex', gap: '10px', marginBottom: '10px' }}>
              <input type="time" value={slot.start} onChange={e => {
                const newSlots = [...inputs.work_slots];
                newSlots[i].start = e.target.value;
                setInputs({...inputs, work_slots: newSlots});
              }} style={{ flex: 1, padding: '10px', border: '1px solid #ddd', borderRadius: '8px' }} />
              <input type="time" value={slot.end} onChange={e => {
                const newSlots = [...inputs.work_slots];
                newSlots[i].end = e.target.value;
                setInputs({...inputs, work_slots: newSlots});
              }} style={{ flex: 1, padding: '10px', border: '1px solid #ddd', borderRadius: '8px' }} />
            </div>
          ))}
        </div>
      )}

      {step === 3 && (
        <div>
          <h4 style={{ marginBottom: '15px' }}>Fixed Commitments</h4>
          <p style={{ fontSize: '12px', color: '#888', marginBottom: '15px' }}>Add recurring meetings, classes, or events.</p>
          <button onClick={() => setInputs({...inputs, fixed_commitments: [...inputs.fixed_commitments, { name: 'Meeting', start: '13:00', end: '14:00' }]})} style={{ width: '100%', padding: '10px', background: '#f0f0f0', border: 'none', borderRadius: '8px', cursor: 'pointer', marginBottom: '15px' }}>+ Add Commitment</button>
          {inputs.fixed_commitments.map((f, i) => (
            <div key={i} style={{ marginBottom: '10px', padding: '10px', border: '1px solid #eee', borderRadius: '8px' }}>
              <input value={f.name} onChange={e => {
                const newF = [...inputs.fixed_commitments];
                newF[i].name = e.target.value;
                setInputs({...inputs, fixed_commitments: newF});
              }} style={{ width: '100%', border: 'none', fontWeight: 'bold', marginBottom: '5px' }} />
              <div style={{ display: 'flex', gap: '10px' }}>
                <input type="time" value={f.start} onChange={e => {
                  const newF = [...inputs.fixed_commitments];
                  newF[i].start = e.target.value;
                  setInputs({...inputs, fixed_commitments: newF});
                }} style={{ flex: 1, padding: '5px', border: '1px solid #eee' }} />
                <input type="time" value={f.end} onChange={e => {
                  const newF = [...inputs.fixed_commitments];
                  newF[i].end = e.target.value;
                  setInputs({...inputs, fixed_commitments: newF});
                }} style={{ flex: 1, padding: '5px', border: '1px solid #eee' }} />
              </div>
            </div>
          ))}
        </div>
      )}

      {step === 4 && (
        <div>
          <h4 style={{ marginBottom: '15px' }}>Lifestyle Integration</h4>
          <p style={{ fontSize: '12px', color: '#888', marginBottom: '15px' }}>Select recovery and growth activities.</p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '10px' }}>
            {['gym', 'reading', 'meditation', 'reflection', 'walking'].map(pref => (
              <button 
                key={pref} 
                onClick={() => {
                  const newPrefs = inputs.recovery_prefs.includes(pref) 
                    ? inputs.recovery_prefs.filter(p => p !== pref)
                    : [...inputs.recovery_prefs, pref];
                  setInputs({...inputs, recovery_prefs: newPrefs});
                }}
                style={{ 
                  padding: '8px 16px', 
                  borderRadius: '20px', 
                  border: '1px solid #ddd', 
                  background: inputs.recovery_prefs.includes(pref) ? '#1a73e8' : '#fff',
                  color: inputs.recovery_prefs.includes(pref) ? '#fff' : '#333',
                  cursor: 'pointer',
                  fontSize: '13px'
                }}
              >
                {pref.toUpperCase()}
              </button>
            ))}
          </div>
        </div>
      )}

      <button onClick={handleNext} style={{ width: '100%', marginTop: '30px', padding: '15px', background: '#333', color: '#fff', border: 'none', borderRadius: '8px', fontWeight: 'bold', cursor: 'pointer' }}>
        {step === 4 ? 'COMPLETE INITIALIZATION' : 'CONTINUE'}
      </button>
    </div>
  );
};

export default TimetableBuilder;
