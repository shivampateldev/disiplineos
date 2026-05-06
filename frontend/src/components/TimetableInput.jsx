import React, { useState } from 'react';

function TimetableInput({ onTimetableCreated }) {
  const [blocks, setBlocks] = useState([
    { id: '1', start_time: '09:00', end_time: '11:00', activity_type: 'work', priority_level: 4, flexibility: 'fixed' },
  ]);

  const handleAddBlock = () => {
    const newId = (blocks.length + 1).toString();
    setBlocks([...blocks, { id: newId, start_time: '', end_time: '', activity_type: 'work', priority_level: 3, flexibility: 'flexible' }]);
  };

  const handleBlockChange = (index, field, value) => {
    const newBlocks = [...blocks];
    newBlocks[index][field] = field === 'priority_level' ? parseInt(value) : value;
    setBlocks(newBlocks);
  };

  const handleSubmit = async () => {
    try {
      const response = await fetch('http://localhost:8000/timetable/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(blocks),
      });
      if (response.ok) {
        const data = await response.json();
        onTimetableCreated(data);
        alert('Timetable created successfully');
      } else {
        const error = await response.json();
        alert('Error: ' + error.detail);
      }
    } catch (err) {
      alert('Failed to connect to server');
    }
  };

  return (
    <div className="card">
      <h3>1. Define Timetable</h3>
      {blocks.map((block, index) => (
        <div key={index} style={{ marginBottom: '10px', padding: '10px', border: '1px solid #ddd' }}>
          <input type="time" value={block.start_time} onChange={(e) => handleBlockChange(index, 'start_time', e.target.value)} />
          <span> to </span>
          <input type="time" value={block.end_time} onChange={(e) => handleBlockChange(index, 'end_time', e.target.value)} />
          <select value={block.activity_type} onChange={(e) => handleBlockChange(index, 'activity_type', e.target.value)}>
            <option value="work">Work</option>
            <option value="rest">Rest</option>
            <option value="personal">Personal</option>
          </select>
          <input type="number" min="1" max="5" value={block.priority_level} onChange={(e) => handleBlockChange(index, 'priority_level', e.target.value)} />
          <select value={block.flexibility} onChange={(e) => handleBlockChange(index, 'flexibility', e.target.value)}>
            <option value="fixed">Fixed</option>
            <option value="flexible">Flexible</option>
          </select>
        </div>
      ))}
      <button onClick={handleAddBlock}>Add Block</button>
      <button onClick={handleSubmit} style={{ marginLeft: '10px' }}>Save Timetable</button>
    </div>
  );
}

export default TimetableInput;
