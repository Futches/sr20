import React, { useState, useEffect } from 'react';
import { progressService } from '../services/api';
import './TrainingLog.css';

const emptySession = {
  session_date: '',
  duration_hours: '',
  lesson_topic: '',
  flight_type: 'dual',
  summary: '',
  notes: ''
};

const emptyMilestone = {
  name: '',
  description: '',
  lesson_topic: '',
  estimated_date: '',
  requires_checkride: false
};

const TrainingLog = () => {
  const [stats, setStats] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [milestones, setMilestones] = useState([]);
  const [sessionForm, setSessionForm] = useState(emptySession);
  const [milestoneForm, setMilestoneForm] = useState(emptyMilestone);
  const [isSavingSession, setIsSavingSession] = useState(false);
  const [isSavingMilestone, setIsSavingMilestone] = useState(false);

  useEffect(() => {
    loadAll();
  }, []);

  const loadAll = async () => {
    await Promise.all([loadStats(), loadSessions(), loadMilestones()]);
  };

  const loadStats = async () => {
    try {
      const response = await progressService.getStats();
      setStats(response);
    } catch (error) {
      console.error('Error loading progress stats:', error);
    }
  };

  const loadSessions = async () => {
    try {
      const response = await progressService.listSessions();
      setSessions(response.sessions);
    } catch (error) {
      console.error('Error loading sessions:', error);
    }
  };

  const loadMilestones = async () => {
    try {
      const response = await progressService.listMilestones();
      setMilestones(response.milestones);
    } catch (error) {
      console.error('Error loading milestones:', error);
    }
  };

  const handleSessionSubmit = async (e) => {
    e.preventDefault();
    if (!sessionForm.session_date || !sessionForm.summary) return;

    setIsSavingSession(true);
    try {
      await progressService.createSession({
        session_date: new Date(sessionForm.session_date).toISOString(),
        duration_hours: sessionForm.duration_hours ? parseFloat(sessionForm.duration_hours) : null,
        lesson_topic: sessionForm.lesson_topic || null,
        flight_type: sessionForm.flight_type || null,
        summary: sessionForm.summary,
        notes: sessionForm.notes || null
      });
      setSessionForm(emptySession);
      await loadSessions();
      await loadStats();
    } catch (error) {
      console.error('Error saving session:', error);
      alert('Error saving training session.');
    } finally {
      setIsSavingSession(false);
    }
  };

  const handleMilestoneSubmit = async (e) => {
    e.preventDefault();
    if (!milestoneForm.name) return;

    setIsSavingMilestone(true);
    try {
      await progressService.createMilestone({
        name: milestoneForm.name,
        description: milestoneForm.description || null,
        lesson_topic: milestoneForm.lesson_topic || null,
        estimated_date: milestoneForm.estimated_date ? new Date(milestoneForm.estimated_date).toISOString() : null,
        requires_checkride: milestoneForm.requires_checkride
      });
      setMilestoneForm(emptyMilestone);
      await loadMilestones();
      await loadStats();
    } catch (error) {
      console.error('Error saving milestone:', error);
      alert('Error saving milestone.');
    } finally {
      setIsSavingMilestone(false);
    }
  };

  const handleCompleteMilestone = async (id) => {
    try {
      await progressService.completeMilestone(id);
      await loadMilestones();
      await loadStats();
    } catch (error) {
      console.error('Error completing milestone:', error);
      alert('Error completing milestone.');
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Training Log</h1>
        <p>Track your training sessions and milestones</p>
      </div>

      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value">{stats.total_sessions}</div>
            <div className="stat-label">Sessions</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.total_hours.toFixed(1)}</div>
            <div className="stat-label">Total Hours</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.completed_milestones}/{stats.total_milestones}</div>
            <div className="stat-label">Milestones</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{Math.round(stats.completion_percentage)}%</div>
            <div className="stat-label">Complete</div>
          </div>
        </div>
      )}

      <div className="card">
        <h2>Log a Training Session</h2>
        <form onSubmit={handleSessionSubmit}>
          <div className="form-row">
            <div className="form-group">
              <label>Date</label>
              <input
                type="date"
                className="form-input"
                value={sessionForm.session_date}
                onChange={(e) => setSessionForm({ ...sessionForm, session_date: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>Duration (hours)</label>
              <input
                type="number"
                step="0.1"
                className="form-input"
                value={sessionForm.duration_hours}
                onChange={(e) => setSessionForm({ ...sessionForm, duration_hours: e.target.value })}
              />
            </div>
            <div className="form-group">
              <label>Flight Type</label>
              <select
                className="form-select"
                value={sessionForm.flight_type}
                onChange={(e) => setSessionForm({ ...sessionForm, flight_type: e.target.value })}
              >
                <option value="dual">Dual</option>
                <option value="solo">Solo</option>
                <option value="sim">Simulator</option>
                <option value="ground">Ground</option>
              </select>
            </div>
          </div>

          <div className="form-group">
            <label>Lesson Topic</label>
            <input
              type="text"
              className="form-input"
              placeholder="e.g., steep turns, instrument approaches, systems review"
              value={sessionForm.lesson_topic}
              onChange={(e) => setSessionForm({ ...sessionForm, lesson_topic: e.target.value })}
            />
          </div>

          <div className="form-group">
            <label>Summary</label>
            <textarea
              className="form-textarea"
              rows="3"
              value={sessionForm.summary}
              onChange={(e) => setSessionForm({ ...sessionForm, summary: e.target.value })}
              required
            />
          </div>

          <div className="form-group">
            <label>Notes (Optional)</label>
            <textarea
              className="form-textarea"
              rows="2"
              value={sessionForm.notes}
              onChange={(e) => setSessionForm({ ...sessionForm, notes: e.target.value })}
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={isSavingSession}>
            {isSavingSession ? 'Saving...' : 'Log Session'}
          </button>
        </form>
      </div>

      <div className="card">
        <h2>Recent Sessions</h2>
        <div className="item-list">
          {sessions.length === 0 ? (
            <div className="empty-state"><p>No sessions logged yet.</p></div>
          ) : (
            sessions.map((s) => (
              <div key={s.id} className="list-item">
                <div>
                  <div className="document-name">{s.lesson_topic || 'Training session'}</div>
                  <div className="list-item-meta">
                    <span>{new Date(s.session_date).toLocaleDateString()}</span>
                    {s.duration_hours && <span>{s.duration_hours}h</span>}
                    {s.flight_type && <span className="badge badge-neutral">{s.flight_type}</span>}
                  </div>
                  <div>{s.summary}</div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>

      <div className="card">
        <h2>Add a Milestone</h2>
        <form onSubmit={handleMilestoneSubmit}>
          <div className="form-row">
            <div className="form-group">
              <label>Name</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g., First Solo, Stage Check, Checkride"
                value={milestoneForm.name}
                onChange={(e) => setMilestoneForm({ ...milestoneForm, name: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>Target Date</label>
              <input
                type="date"
                className="form-input"
                value={milestoneForm.estimated_date}
                onChange={(e) => setMilestoneForm({ ...milestoneForm, estimated_date: e.target.value })}
              />
            </div>
          </div>
          <div className="form-group">
            <label>Description (Optional)</label>
            <textarea
              className="form-textarea"
              rows="2"
              value={milestoneForm.description}
              onChange={(e) => setMilestoneForm({ ...milestoneForm, description: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label>
              <input
                type="checkbox"
                checked={milestoneForm.requires_checkride}
                onChange={(e) => setMilestoneForm({ ...milestoneForm, requires_checkride: e.target.checked })}
              />
              {' '}Requires a checkride / stage check
            </label>
          </div>
          <button type="submit" className="btn btn-primary" disabled={isSavingMilestone}>
            {isSavingMilestone ? 'Saving...' : 'Add Milestone'}
          </button>
        </form>
      </div>

      <div className="card">
        <h2>Milestones</h2>
        <div className="item-list">
          {milestones.length === 0 ? (
            <div className="empty-state"><p>No milestones added yet.</p></div>
          ) : (
            milestones.map((m) => (
              <div key={m.id} className="list-item">
                <div>
                  <div className="document-name">{m.name}</div>
                  <div className="list-item-meta">
                    {m.estimated_date && <span>Target: {new Date(m.estimated_date).toLocaleDateString()}</span>}
                    {m.requires_checkride && <span className="badge badge-warning">Checkride</span>}
                    <span className={`badge ${m.is_completed ? 'badge-success' : 'badge-neutral'}`}>
                      {m.is_completed ? 'Completed' : 'Pending'}
                    </span>
                  </div>
                  {m.description && <div>{m.description}</div>}
                </div>
                {!m.is_completed && (
                  <button className="btn btn-primary" onClick={() => handleCompleteMilestone(m.id)}>
                    Mark Complete
                  </button>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default TrainingLog;
