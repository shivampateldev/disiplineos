import React, { useState, useEffect } from 'react';

const TimelineView = ({ timeline }) => {
  if (!timeline || !timeline.daily_plan) {
    return (
      <div style={{ textAlign: 'center', padding: '40px', color: '#888' }}>
        <p>No active schedule. Submit a plan to generate your timeline.</p>
      </div>
    );
  }

  const getCurrentTime = () => {
    const now = new Date();
    return `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;
  };

  const [currentTime, setCurrentTime] = useState(getCurrentTime());

  useEffect(() => {
    const timer = setInterval(() => setCurrentTime(getCurrentTime()), 10000);
    return () => clearInterval(timer);
  }, []);

  const isSimplified = timeline.onboarding_config?.mode === 'simplified';

  if (isSimplified) {
    const allSegments = Object.values(timeline.daily_plan.block_assignments).flat();
    return (
      <div style={{ padding: '20px' }}>
        <div style={{ marginBottom: '30px', textAlign: 'center' }}>
          <h2 style={{ margin: '0 0 10px 0' }}>Today's Focus</h2>
          <p style={{ fontSize: '13px', color: '#666' }}>We're starting light. No strict times today—just focus on these steps.</p>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
          {allSegments.map((s, i) => (
            <div key={i} style={{ padding: '20px', background: '#fff', border: '1px solid #eee', borderRadius: '12px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', boxShadow: '0 4px 6px rgba(0,0,0,0.02)' }}>
               <div>
                 <div style={{ fontWeight: 'bold', fontSize: '16px' }}>{s.name}</div>
                 <div style={{ fontSize: '12px', color: '#999' }}>Goal: {s.duration} mins</div>
               </div>
               {s.completed ? <span style={{ color: '#4CAF50', fontWeight: 'bold' }}>COMPLETED</span> : <span style={{ color: '#1a73e8', fontSize: '12px', fontWeight: 'bold' }}>READY</span>}
            </div>
          ))}
        </div>
        <div style={{ marginTop: '40px', padding: '20px', background: '#f8f9fa', borderRadius: '12px', textAlign: 'center' }}>
          <h4 style={{ fontSize: '14px', marginBottom: '8px' }}>Energy Check</h4>
          <p style={{ fontSize: '12px', color: '#888' }}>How are you feeling? (Push / Steady / Recovery)</p>
          <div style={{ display: 'flex', gap: '10px', justifyContent: 'center', marginTop: '15px' }}>
             {['Push', 'Steady', 'Recovery'].map(mode => (
               <button key={mode} style={{ padding: '8px 16px', background: '#fff', border: '1px solid #ddd', borderRadius: '20px', fontSize: '12px', cursor: 'pointer' }}>{mode}</button>
             ))}
          </div>
        </div>
      </div>
    );
  }

  const getNextTransition = () => {
    const { block_assignments } = timeline.daily_plan;
    const futureBlocks = Object.keys(block_assignments)
      .map(id => id.split('_')[0])
      .filter(start => start > currentTime)
      .sort();
    
    if (futureBlocks.length === 0) return null;
    const next = futureBlocks[0];
    
    // Simple diff calculation
    const [ch, cm] = currentTime.split(':').map(Number);
    const [nh, nm] = next.split(':').map(Number);
    const diff = (nh * 60 + nm) - (ch * 60 + cm);
    return { time: next, minutes: diff };
  };

  const nextTransition = getNextTransition();

  const { block_assignments } = timeline.daily_plan;
  const blocks = Object.entries(block_assignments)
    .map(([id, segments]) => ({ id, segments }))
    .sort((a, b) => {
      // Find block details from full_timetable if available, otherwise use mock/extracted
      // For now, we'll assume they are ordered in block_assignments if sorted earlier
      return 0; 
    });

  return (
    <div style={{ padding: '20px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2 style={{ margin: 0 }}>Structure</h2>
        {nextTransition && (
          <div style={{ fontSize: '13px', fontWeight: 'bold', color: '#1a73e8' }}>
            NEXT: {nextTransition.time} ({nextTransition.minutes}m)
          </div>
        )}
        <div style={{ display: 'flex', gap: '10px' }}>
          <span style={{ padding: '4px 12px', background: '#E3F2FD', color: '#1976D2', borderRadius: '20px', fontSize: '11px', fontWeight: 'bold' }}>
            {timeline.progression_state?.toUpperCase()}
          </span>
          <span style={{ padding: '4px 12px', background: '#F5F5F5', color: '#666', borderRadius: '20px', fontSize: '11px', fontWeight: 'bold' }}>
            {timeline.trajectory_signal?.toUpperCase()} TRAJECTORY
          </span>
        </div>
      </div>

      {timeline.performance_summary && (
        <div style={{ marginBottom: '25px', padding: '15px', background: '#fff', border: '1px solid #eee', borderRadius: '12px' }}>
          <div style={{ display: 'flex', gap: '15px', marginBottom: '15px', justifyContent: 'center' }}>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '20px', fontWeight: 'bold' }}>{Math.round(timeline.performance_summary.execution_score)}</div>
              <div style={{ fontSize: '9px', color: '#bbb', fontWeight: 'bold' }}>EXECUTION</div>
            </div>
            <div style={{ textAlign: 'center' }}>
              <div style={{ fontSize: '20px', fontWeight: 'bold' }}>{Math.round(timeline.performance_summary.consistency_score)}</div>
              <div style={{ fontSize: '9px', color: '#bbb', fontWeight: 'bold' }}>CONSISTENCY</div>
            </div>
          </div>
          <div style={{ padding: '10px', background: '#f9f9f9', borderRadius: '8px', fontSize: '12px', color: '#555', textAlign: 'center', borderLeft: '3px solid #333' }}>
            "{timeline.performance_summary.insight_message}"
          </div>
        </div>
      )}

      <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', position: 'relative' }}>
        {blocks.map(({ id, segments }) => {
          const hasTasks = segments.length > 0;
          return (
            <div key={id} style={{ display: 'flex', gap: '15px' }}>
              <div style={{ width: '50px', fontSize: '11px', color: '#999', paddingTop: '10px', textAlign: 'right' }}>
                {/* Block ID usually contains time or we look it up */}
                {id.split('_')[0]} 
              </div>
              <div style={{ 
                flex: 1, 
                padding: '12px', 
                background: hasTasks ? '#fff' : '#fcfcfc', 
                border: hasTasks ? '1px solid #e0e0e0' : '1px dashed #eee',
                borderRadius: '8px',
                minHeight: '40px'
              }}>
                <div style={{ fontSize: '10px', fontWeight: 'bold', color: hasTasks ? '#333' : '#ccc', marginBottom: hasTasks ? '8px' : 0 }}>
                  BLOCK: {id.toUpperCase()}
                </div>
                {segments.map((s, i) => (
                  <div key={i} style={{ 
                    padding: '8px', 
                    background: s.completed ? '#f5f5f5' : '#E3F2FD', 
                    borderRadius: '4px', 
                    fontSize: '13px', 
                    marginBottom: '4px',
                    borderLeft: `3px solid ${s.completed ? '#999' : '#2196F3'}`,
                    display: 'flex',
                    justifyContent: 'space-between'
                  }}>
                    <span>{s.name}</span>
                    <span style={{ fontSize: '10px', color: '#888' }}>{s.duration}m</span>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default TimelineView;
