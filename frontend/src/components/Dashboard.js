import React, { useState, useEffect } from 'react';
import './Dashboard.css';

function Dashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [conversations, setConversations] = useState([]);
  const [loading, setLoading] = useState(true);

  // Charge les données analytics
  const loadAnalytics = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/analytics');
      const data = await response.json();
      setAnalytics(data);
    } catch (error) {
      console.error('Erreur chargement analytics:', error);
    }
  };

  // Charge l'historique des conversations
  const loadConversations = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/conversations');
      const data = await response.json();
      setConversations(data);
    } catch (error) {
      console.error('Erreur chargement conversations:', error);
    }
  };

  useEffect(() => {
    const loadData = async () => {
      await Promise.all([loadAnalytics(), loadConversations()]);
      setLoading(false);
    };
    
    loadData();
    
    // Actualise toutes les 30 secondes
    const interval = setInterval(loadAnalytics, 30000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="dashboard-loading">
        <div className="loading-spinner"></div>
        <p>Chargement des analytics...</p>
      </div>
    );
  }

  if (!analytics) {
    return (
      <div className="dashboard-error">
        <h3>❌ Impossible de charger les analytics</h3>
        <p>Vérifiez que le serveur backend est démarré</p>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>📊 Dashboard Analytics</h1>
        <p>Statistiques en temps réel du chatbot ESIC</p>
      </header>

      {/* METRIQUES PRINCIPALES */}
      <div className="metrics-grid">
        <div className="metric-card">
          <div className="metric-value">{analytics.total_questions || 0}</div>
          <div className="metric-label">Questions totales</div>
          <div className="metric-icon">❓</div>
        </div>

        <div className="metric-card">
          <div className="metric-value">{Object.keys(analytics.intent_distribution || {}).length}</div>
          <div className="metric-label">Intentions détectées</div>
          <div className="metric-icon">🎯</div>
        </div>

        <div className="metric-card">
          <div className="metric-value">{conversations.length}</div>
          <div className="metric-label">Conversations</div>
          <div className="metric-icon">💬</div>
        </div>

        <div className="metric-card">
          <div className="metric-value">{analytics.ai_status === 'active' ? '✅' : '❌'}</div>
          <div className="metric-label">Statut IA</div>
          <div className="metric-icon">🤖</div>
        </div>
      </div>

      {/* RÉPARTITION DES INTENTIONS */}
      <div className="dashboard-section">
        <h2>🎯 Répartition des Intentions IA</h2>
        <div className="intent-distribution">
          {Object.entries(analytics.intent_distribution || {}).map(([intent, count]) => (
            <div key={intent} className="intent-item">
              <div className="intent-name">
                {intent === 'horaires' && '🕒 Horaires'}
                {intent === 'contacts' && '📞 Contacts'}
                {intent === 'formations' && '🎓 Formations'}
                {intent === 'salutation' && '👋 Salutations'}
                {intent === 'remerciement' && '😊 Remerciements'}
                {intent === 'general' && '❓ Général'}
              </div>
              <div className="intent-bar">
                <div 
                  className="intent-fill"
                  style={{ 
                    width: `${(count / analytics.total_questions) * 100}%`,
                    backgroundColor: getIntentColor(intent)
                  }}
                ></div>
              </div>
              <div className="intent-count">{count}</div>
            </div>
          ))}
        </div>
      </div>

      {/* TOP 5 DES QUESTIONS */}
      <div className="dashboard-section">
        <h2>🔥 Top 5 des Questions Récentes</h2>
        <div className="top-questions">
          {(analytics.top_questions || []).map((question, index) => (
            <div key={index} className="question-item">
              <span className="question-rank">#{index + 1}</span>
              <span className="question-text">{question}</span>
            </div>
          ))}
          {(!analytics.top_questions || analytics.top_questions.length === 0) && (
            <p className="no-data">Aucune question encore posée</p>
          )}
        </div>
      </div>

      {/* HISTORIQUE DES CONVERSATIONS */}
      <div className="dashboard-section">
        <h2>📝 Historique Récent</h2>
        <div className="conversations-list">
          {conversations.slice(0, 10).map((conv, index) => (
            <div key={index} className="conversation-item">
              <div className="conversation-time">{conv.timestamp}</div>
              <div className="conversation-question">
                <strong>❓</strong> {conv.question}
              </div>
              <div className="conversation-answer">
                <strong>🤖</strong> {conv.answer.substring(0, 100)}...
              </div>
            </div>
          ))}
          {conversations.length === 0 && (
            <p className="no-data">Aucune conversation enregistrée</p>
          )}
        </div>
      </div>

      {/* BOUTON ACTUALISER */}
      <div className="dashboard-actions">
        <button onClick={loadAnalytics} className="refresh-button">
          🔄 Actualiser les données
        </button>
      </div>
    </div>
  );
}

// Couleurs pour les intentions
function getIntentColor(intent) {
  const colors = {
    'horaires': '#3498db',
    'contacts': '#2ecc71', 
    'formations': '#9b59b6',
    'salutation': '#f39c12',
    'remerciement': '#e74c3c',
    'general': '#95a5a6'
  };
  return colors[intent] || '#95a5a6';
}

export default Dashboard;