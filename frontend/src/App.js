import React, { useState, useEffect } from 'react';
import './App.css';
import Dashboard from './components/Dashboard.js';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [currentView, setCurrentView] = useState('chat'); // 'chat' ou 'dashboard'

  // Charge l'historique au démarrage
  useEffect(() => {
    if (currentView === 'chat') {
      loadConversationHistory();
    }
  }, [currentView]);

  const loadConversationHistory = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/conversations');
      const conversations = await response.json();
      
      const historyMessages = conversations.flatMap(conv => [
        { text: conv.question, sender: 'user', time: conv.timestamp },
        { text: conv.answer, sender: 'bot', time: conv.timestamp }
      ]).reverse();
      
      setMessages(historyMessages);
    } catch (error) {
      console.log('Aucun historique chargé');
    }
  };

  const sendMessage = async () => {
    if (!inputValue.trim()) return;

    const userMessage = { 
      text: inputValue, 
      sender: 'user', 
      time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}) 
    };
    setMessages(prev => [...prev, userMessage]);
    
    try {
      const response = await fetch('http://localhost:5000/api/ask', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Accept': 'application/json'
        },
        body: JSON.stringify({ question: inputValue })
      });
      
      if (!response.ok) throw new Error('Erreur réseau');
      
      const data = await response.json();
      
      const botMessage = { 
        text: data.answer, 
        sender: 'bot', 
        time: data.timestamp
      };
      setMessages(prev => [...prev, botMessage]);
      
    } catch (error) {
      console.error('Erreur:', error);
      const errorMessage = { 
        text: '❌ Service temporairement indisponible', 
        sender: 'bot', 
        time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}) 
      };
      setMessages(prev => [...prev, errorMessage]);
    }
    
    setInputValue('');
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      sendMessage();
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  // Rendu du Dashboard
  if (currentView === 'dashboard') {
    return <Dashboard />;
  }

  // Rendu du Chat
  return (
    <div className="App">
      <header className="chat-header">
        <h1>🤖 Assistant Campus ESIC</h1>
        <p>Je peux vous aider avec les horaires, contacts et services du campus</p>
        
        <div className="header-actions">
          <button onClick={() => setCurrentView('dashboard')} className="dashboard-button">
            📊 Dashboard Analytics
          </button>
          <button onClick={clearChat} className="clear-button">
            🗑️ Effacer l'historique
          </button>
        </div>
      </header>
      
      <div className="chat-container">
        <div className="messages-container" id="messagesContainer">
          {messages.length === 0 ? (
            <div className="welcome-message">
              <p>👋 Bonjour ! Je suis votre assistant campus.</p>
              <p>Posez-moi vos questions sur :</p>
              <ul>
                <li>📚 Horaires de la bibliothèque</li>
                <li>🍽️ Horaires du restaurant universitaire</li>
                <li>📞 Contacts de la scolarité</li>
                <li>🕒 Horaires des services</li>
              </ul>
            </div>
          ) : (
            messages.map((msg, index) => (
              <div key={index} className={`message ${msg.sender}`}>
                <div className="message-text">{msg.text}</div>
                <div className="message-time">{msg.time}</div>
              </div>
            ))
          )}
        </div>
        
        <div className="input-container">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Exemple: Quels sont les horaires de la bibliothèque ?"
            className="message-input"
          />
          <button onClick={sendMessage} className="send-button">
            ➤ Envoyer
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;