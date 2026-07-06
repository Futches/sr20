import React, { useState, useEffect } from 'react';
import { documentService } from '../services/api';
import './DocumentUpload.css';

const DOCUMENT_TYPE_LABELS = {
  poh: 'POH',
  checklist: 'Checklist',
  syllabus: 'Syllabus',
  lesson_notes: 'Lesson Notes',
  other: 'Other'
};

const DocumentUpload = () => {
  const [documents, setDocuments] = useState([]);
  const [stats, setStats] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [documentType, setDocumentType] = useState('poh');
  const [description, setDescription] = useState('');
  const [filterType, setFilterType] = useState('all');

  useEffect(() => {
    loadDocuments();
    loadStats();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filterType]);

  const loadDocuments = async () => {
    try {
      const typeFilter = filterType === 'all' ? null : filterType;
      const response = await documentService.list(typeFilter);
      setDocuments(response.documents);
    } catch (error) {
      console.error('Error loading documents:', error);
    }
  };

  const loadStats = async () => {
    try {
      const response = await documentService.getStats();
      setStats(response);
    } catch (error) {
      console.error('Error loading stats:', error);
    }
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    setSelectedFile(file);
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!selectedFile) return;

    setIsUploading(true);
    try {
      await documentService.upload(selectedFile, documentType, description);
      setSelectedFile(null);
      setDescription('');
      e.target.reset();
      await loadDocuments();
      await loadStats();
      alert('Document uploaded successfully!');
    } catch (error) {
      console.error('Error uploading document:', error);
      alert('Error uploading document. Please try again.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this document?')) return;

    try {
      await documentService.delete(id);
      await loadDocuments();
      await loadStats();
    } catch (error) {
      console.error('Error deleting document:', error);
      alert('Error deleting document.');
    }
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  const getStatusBadge = (status) => {
    const badges = {
      0: { text: 'Processing', class: 'badge-warning' },
      1: { text: 'Processed', class: 'badge-success' },
      2: { text: 'Error', class: 'badge-error' }
    };
    return badges[status] || badges[0];
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <h1>Document Management</h1>
        <p>Upload and manage your SR20 POH, checklists, syllabus, and lesson notes</p>
      </div>

      {stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value">{stats.total_documents}</div>
            <div className="stat-label">Total Documents</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.by_type.poh || 0}</div>
            <div className="stat-label">POH</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.by_type.checklist || 0}</div>
            <div className="stat-label">Checklists</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{stats.by_type.syllabus || 0}</div>
            <div className="stat-label">Syllabus</div>
          </div>
        </div>
      )}

      <div className="card">
        <h2>Upload New Document</h2>
        <form onSubmit={handleUpload} className="upload-form">
          <div className="form-group">
            <label>Document Type</label>
            <select
              value={documentType}
              onChange={(e) => setDocumentType(e.target.value)}
              className="form-select"
            >
              <option value="poh">POH (Pilot's Operating Handbook)</option>
              <option value="checklist">Checklist</option>
              <option value="syllabus">Training Syllabus</option>
              <option value="lesson_notes">Lesson Notes</option>
              <option value="other">Other</option>
            </select>
          </div>

          <div className="form-group">
            <label>File</label>
            <input
              type="file"
              onChange={handleFileSelect}
              accept=".pdf,.txt,.md,.doc,.docx"
              className="form-file"
              required
            />
            {selectedFile && (
              <div className="file-info">
                Selected: {selectedFile.name} ({formatFileSize(selectedFile.size)})
              </div>
            )}
          </div>

          <div className="form-group">
            <label>Description (Optional)</label>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="form-textarea"
              placeholder="Add notes about this document..."
              rows="3"
            />
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            disabled={!selectedFile || isUploading}
          >
            {isUploading ? 'Uploading...' : 'Upload Document'}
          </button>
        </form>
      </div>

      <div className="documents-section">
        <div className="section-header">
          <h2>Your Documents</h2>
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value)}
            className="form-select filter-select"
          >
            <option value="all">All Types</option>
            <option value="poh">POH</option>
            <option value="checklist">Checklists</option>
            <option value="syllabus">Syllabus</option>
            <option value="lesson_notes">Lesson Notes</option>
            <option value="other">Other</option>
          </select>
        </div>

        <div className="item-list">
          {documents.length === 0 ? (
            <div className="empty-state">
              <p>No documents uploaded yet. Upload your first document above!</p>
            </div>
          ) : (
            documents.map((doc) => (
              <div key={doc.id} className="document-item card">
                <div className="document-info">
                  <div className="document-name">{doc.filename}</div>
                  <div className="list-item-meta">
                    <span>{DOCUMENT_TYPE_LABELS[doc.document_type] || doc.document_type}</span>
                    <span>{formatFileSize(doc.file_size)}</span>
                    <span className={`badge ${getStatusBadge(doc.is_processed).class}`}>
                      {getStatusBadge(doc.is_processed).text}
                    </span>
                  </div>
                  {doc.description && (
                    <div className="document-description">{doc.description}</div>
                  )}
                  {doc.created_at && (
                    <div className="document-date">
                      Uploaded: {new Date(doc.created_at).toLocaleString()}
                    </div>
                  )}
                </div>
                <button
                  onClick={() => handleDelete(doc.id)}
                  className="btn-delete"
                  title="Delete document"
                >
                  🗑️
                </button>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default DocumentUpload;
