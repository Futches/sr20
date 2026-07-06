import React, { useState, useEffect } from 'react';
import { requirementsService } from '../services/api';
import './Requirements.css';

const CATEGORY_LABELS = {
  flight_hours: 'Flight Hours',
  ground_school: 'Ground School',
  endorsement: 'Endorsement',
  checkride_prep: 'Checkride Prep',
  systems_knowledge: 'Systems Knowledge',
  other: 'Other'
};

const STATUS_LABELS = {
  not_started: 'Not Started',
  in_progress: 'In Progress',
  completed: 'Completed',
  endorsed: 'Endorsed'
};

const STATUS_BADGE_CLASS = {
  not_started: 'badge-neutral',
  in_progress: 'badge-warning',
  completed: 'badge-success',
  endorsed: 'badge-success'
};

const emptyForm = {
  name: '',
  category: 'flight_hours',
  description: '',
  hours_required: '',
  instructor: ''
};

const Requirements = () => {
  const [items, setItems] = useState([]);
  const [stats, setStats] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    loadItems();
    loadStats();
  }, []);

  const loadItems = async () => {
    try {
      const response = await requirementsService.listItems();
      setItems(response.items);
    } catch (error) {
      console.error('Error loading requirements:', error);
    }
  };

  const loadStats = async () => {
    try {
      const response = await requirementsService.getStats();
      setStats(response);
    } catch (error) {
      console.error('Error loading requirement stats:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!form.name) return;

    setIsSaving(true);
    try {
      await requirementsService.createItem({
        name: form.name,
        category: form.category,
        description: form.description || null,
        hours_required: form.hours_required ? parseFloat(form.hours_required) : null,
        instructor: form.instructor || null
      });
      setForm(emptyForm);
      await loadItems();
      await loadStats();
    } catch (error) {
      console.error('Error creating requirement:', error);
      alert('Error creating requirement.');
    } finally {
      setIsSaving(false);
    }
  };

  const handleLogHours = async (item) => {
    const input = window.prompt(`Hours completed so far for "${item.name}":`, item.hours_completed);
    if (input === null) return;
    const hours = parseFloat(input);
    if (Number.isNaN(hours)) return;

    try {
      await requirementsService.updateItem(item.id, { hours_completed: hours });
      await loadItems();
      await loadStats();
    } catch (error) {
      console.error('Error updating requirement:', error);
      alert('Error updating requirement.');
    }
  };

  const handleMarkEndorsed = async (item) => {
    try {
      await requirementsService.updateItem(item.id, { status: 'endorsed' });
      await loadItems();
      await loadStats();
    } catch (error) {
      console.error('Error updating requirement:', error);
      alert('Error updating requirement.');
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this requirement?')) return;
    try {
      await requirementsService.deleteItem(id);
      await loadItems();
      await loadStats();
    } catch (error) {
      console.error('Error deleting requirement:', error);
      alert('Error deleting requirement.');
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Training Requirements</h1>
        <p>Track SR20 transition training requirements, hours, and endorsements</p>
      </div>

      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value">{stats.total_items}</div>
            <div className="stat-label">Total Requirements</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.by_status.completed || 0}</div>
            <div className="stat-label">Completed</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.by_status.endorsed || 0}</div>
            <div className="stat-label">Endorsed</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.outstanding_items.length}</div>
            <div className="stat-label">Outstanding</div>
          </div>
        </div>
      )}

      <div className="card">
        <h2>Add a Requirement</h2>
        <form onSubmit={handleSubmit}>
          <div className="form-row">
            <div className="form-group">
              <label>Name</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g., 25 hrs dual SR20 time"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>Category</label>
              <select
                className="form-select"
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value })}
              >
                {Object.entries(CATEGORY_LABELS).map(([value, label]) => (
                  <option key={value} value={value}>{label}</option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label>Hours Required (Optional)</label>
              <input
                type="number"
                step="0.1"
                className="form-input"
                value={form.hours_required}
                onChange={(e) => setForm({ ...form, hours_required: e.target.value })}
              />
            </div>
          </div>

          <div className="form-group">
            <label>Instructor (Optional)</label>
            <input
              type="text"
              className="form-input"
              value={form.instructor}
              onChange={(e) => setForm({ ...form, instructor: e.target.value })}
            />
          </div>

          <div className="form-group">
            <label>Description (Optional)</label>
            <textarea
              className="form-textarea"
              rows="2"
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={isSaving}>
            {isSaving ? 'Saving...' : 'Add Requirement'}
          </button>
        </form>
      </div>

      <div className="card">
        <h2>All Requirements</h2>
        <div className="item-list">
          {items.length === 0 ? (
            <div className="empty-state"><p>No requirements tracked yet.</p></div>
          ) : (
            items.map((item) => (
              <div key={item.id} className="list-item">
                <div>
                  <div className="document-name">{item.name}</div>
                  <div className="list-item-meta">
                    <span>{CATEGORY_LABELS[item.category] || item.category}</span>
                    {item.hours_required != null && (
                      <span>{item.hours_completed || 0} / {item.hours_required} hrs</span>
                    )}
                    <span className={`badge ${STATUS_BADGE_CLASS[item.status] || 'badge-neutral'}`}>
                      {STATUS_LABELS[item.status] || item.status}
                    </span>
                  </div>
                  {item.description && <div>{item.description}</div>}
                </div>
                <div className="requirement-actions">
                  {item.hours_required != null && (
                    <button className="btn btn-primary" onClick={() => handleLogHours(item)}>
                      Log Hours
                    </button>
                  )}
                  {item.status !== 'endorsed' && (
                    <button className="btn btn-primary" onClick={() => handleMarkEndorsed(item)}>
                      Mark Endorsed
                    </button>
                  )}
                  <button className="btn-delete" title="Delete" onClick={() => handleDelete(item.id)}>
                    🗑️
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default Requirements;
