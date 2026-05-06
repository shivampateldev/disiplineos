import React, { useState } from 'react';

function DailyPlanning({ onPlanCreated }) {
  const [tasks, setTasks] = useState([
    { id: '1', name: '', priority: 3, estimated_duration: 30, preferred_block: '', flexibility: 'medium' },
  ]);

  const handleAddTask = () => {
    const newId = (tasks.length + 1).toString();
    setTasks([...tasks, { id: newId, name: '', priority: 3, estimated_duration: 30, preferred_block: '', flexibility: 'medium' }]);
  };

  const handleTaskChange = (index, field, value) => {
    const newTasks = [...tasks];
    newTasks[index][field] = (field === 'priority' || field === 'estimated_duration') ? parseInt(value) : value;
    setTasks(newTasks);
  };

  const handleSubmit = async () => {
    try {
      const response = await fetch('http://localhost:8000/plan/create', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(tasks.filter(t => t.name.trim() !== '')),
      });
      if (response.ok) {
        const data = await response.json();
        onPlanCreated(data);
        alert('Plan generated successfully');
      } else {
        const error = await response.json();
        alert('Error: ' + error.detail);
      }
    } catch (err) {
      alert('Failed to connect to server');
    }
  };

  return (
    <div className="card" style={{ marginTop: '20px' }}>
      <h3>2. Daily Task Planning</h3>
      {tasks.map((task, index) => (
        <div key={index} style={{ marginBottom: '10px', padding: '10px', border: '1px solid #eee' }}>
          <input placeholder="Task Name" value={task.name} onChange={(e) => handleTaskChange(index, 'name', e.target.value)} />
          <input type="number" placeholder="Pri" min="1" max="5" value={task.priority} onChange={(e) => handleTaskChange(index, 'priority', e.target.value)} />
          <input type="number" placeholder="Min" value={task.estimated_duration} onChange={(e) => handleTaskChange(index, 'estimated_duration', e.target.value)} />
          <input placeholder="Block ID (opt)" value={task.preferred_block} onChange={(e) => handleTaskChange(index, 'preferred_block', e.target.value)} />
          <select value={task.flexibility} onChange={(e) => handleTaskChange(index, 'flexibility', e.target.value)}>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>
        </div>
      ))}
      <button onClick={handleAddTask}>Add Task</button>
      <button onClick={handleSubmit} style={{ marginLeft: '10px' }}>Generate Plan</button>
    </div>
  );
}

export default DailyPlanning;
