import React, { useState, useEffect, useRef } from 'react';
import { qaService } from '../services/api';
import { useVoiceRecognition } from '../hooks/useVoiceRecognition';
import './QAInterface.css';

const QAInterface = () => {
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationHistory, setConversationHistory] = useState([]);
  const messagesEndRef = useRef(null);

  const {
    isListening,
    transcript,
    isSupported,
    startListening,
    stopListening,
    resetTranscript
  } = useVoiceRecognition();

  // Update question when voice transcript changes
  useEffect(() => {
    if (transcript) {
      setQuestion(transcript);
    }
  }, [transcript]);

  // Scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!question.trim() || isLoading) return;

    const userQuestion = question.trim();
    setQuestion('');
    resetTranscript();

    // Add user message
    const userMessage = {
      role: 'user',
      content: userQuestion,
      timestamp: new Date()
    };
    setMessages(prev => [...prev, userMessage]);

    // Update conversation history
    const newHistory = [
      ...conversationHistory,
      { role: 'user', content: userQuestion }
    ];

    setIsLoading(true);

    try {
      const response = await qaService.askQuestion(userQuestion, newHistory);

      // Add assistant message
      const assistantMessage = {
        role: 'assistant',
        content: response.answer,
        sources: response.sources,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, assistantMessage]);

      // Update conversation history
      setConversationHistory([
        ...newHistory,
        { role: 'assistant', content: response.answer }
      ]);

    } catch (error) {
      console.error('Error asking question:', error);
      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your question. Please try again.',
        timestamp: new Date(),
        isError: true
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleVoiceToggle = () => {
    if (isListening) {
      stopListening();
    } else {
      startListening();
    }
  };

  const suggestedQuestions = [
    "What are the V-speeds for the SR20?",
    "What's the procedure for a CAPS deployment?",
    "Walk me through the SR20 fuel system",
    "What's covered on the private pilot stage check?"
  ];

  const handleSuggestedQuestion = (q) => {
    setQuestion(q);
  };

  return (
    <div className="qa-interface">
      <div className="qa-header">
        <h1>Ask a Question</h1>
        <p>Get instant answers from your SR20 POH, checklists, and syllabus</p>
      </div>

      {messages.length === 0 && (
        <div className="suggested-questions">
          <h3>Try asking:</h3>
          <div className="suggestions-grid">
            {suggestedQuestions.map((q, idx) => (
              <button
                key={idx}
                className="suggestion-btn"
                onClick={() => handleSuggestedQuestion(q)}
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}

      <div className="messages-container">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role}`}>
            <div className="message-header">
              <span className="message-role">
                {msg.role === 'user' ? 'You' : 'Assistant'}
              </span>
              <span className="message-time">
                {msg.timestamp.toLocaleTimeString()}
              </span>
            </div>
            <div className="message-content">{msg.content}</div>
            {msg.sources && msg.sources.length > 0 && (
              <div className="message-sources">
                <strong>Sources:</strong>
                <ul>
                  {msg.sources.map((source, sidx) => (
                    <li key={sidx}>
                      {source.document} (Page {source.page})
                      <span className="relevance-score">
                        {Math.round(source.relevance_score * 100)}% relevant
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}
        {isLoading && (
          <div className="message assistant loading">
            <div className="loading-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSubmit} className="qa-input-form">
        <div className="input-wrapper">
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask about V-speeds, systems, procedures..."
            className="question-input"
            disabled={isLoading}
          />
          {isSupported && (
            <button
              type="button"
              onClick={handleVoiceToggle}
              className={`voice-btn ${isListening ? 'listening' : ''}`}
              title={isListening ? 'Stop listening' : 'Start voice input'}
            >
              🎤
            </button>
          )}
          <button
            type="submit"
            className="submit-btn"
            disabled={!question.trim() || isLoading}
          >
            {isLoading ? 'Thinking...' : 'Ask'}
          </button>
        </div>
        {isListening && (
          <div className="listening-indicator">
            🎤 Listening... Speak now
          </div>
        )}
      </form>
    </div>
  );
};

export default QAInterface;
