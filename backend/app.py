from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import mysql.connector
import json
import os
from datetime import datetime
import sys
import re

# Ajout du chemin pour les modules IA
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai_models'))

from simple_intent_classifier import SimpleIntentClassifier

app = Flask(__name__)
CORS(app)  # Autorise les requêtes depuis React

# ==================== SÉCURITÉ - RATE LIMITING ====================
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# ==================== CONFIGURATION MYSQL ====================
def get_db_connection():
    """Établit une connexion à la base MySQL"""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",           # Utilisateur par défaut XAMPP
            password="",           # Mot de passe par défaut (vide)
            database="chatbot_campus",
            charset='utf8mb4'
        )
        print("✅ Connexion MySQL établie")
        return conn
    except Exception as e:
        print(f"❌ Erreur connexion MySQL: {e}")
        return None

# ==================== INITIALISATION IA ====================
print("🔧 Chargement du modèle IA...")
intent_classifier = SimpleIntentClassifier()
intent_classifier.train()

# ==================== FONCTIONS MYSQL ====================

def search_in_mysql(question):
    """Recherche une réponse dans la base MySQL"""
    try:
        conn = get_db_connection()
        if not conn:
            return None
            
        cursor = conn.cursor()
        
        # Recherche par mot-clé dans les patterns
        question_lower = question.lower()
        
        cursor.execute("SELECT category, answer FROM knowledge_base WHERE %s LIKE CONCAT('%', question_pattern, '%')", (question_lower,))
        result = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        if result:
            category, answer = result
            print(f"🔍 MySQL: Trouvé dans catégorie '{category}'")
            return answer
        else:
            return None
            
    except Exception as e:
        print(f"❌ Erreur recherche MySQL: {e}")
        return None

def save_conversation(question, answer):
    """Sauvegarde la conversation dans MySQL"""
    try:
        conn = get_db_connection()
        if not conn:
            print("❌ Impossible de se connecter à MySQL pour sauvegarder")
            return
            
        cursor = conn.cursor()
        
        # Utilise l'IA pour détecter l'intention
        intent, confidence = intent_classifier.predict(question)
        
        # Insère la conversation
        cursor.execute(
            "INSERT INTO conversations (question, answer, intent, confidence, user_ip) VALUES (%s, %s, %s, %s, %s)",
            (question, answer, intent, confidence, request.remote_addr if request else '127.0.0.1')
        )
        
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"💾 Conversation sauvegardée dans MySQL (intent: {intent})")
            
    except Exception as e:
        print(f"❌ Erreur sauvegarde MySQL: {e}")

def load_conversations():
    """Charge l'historique des conversations depuis MySQL"""
    try:
        conn = get_db_connection()
        if not conn:
            return []
            
        cursor = conn.cursor()
        cursor.execute("SELECT question, answer, timestamp FROM conversations ORDER BY timestamp DESC LIMIT 50")
        conversations = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return [{
            'question': conv[0],
            'answer': conv[1],
            'timestamp': conv[2].strftime('%H:%M') if conv[2] else '00:00'
        } for conv in conversations]
        
    except Exception as e:
        print(f"❌ Erreur chargement MySQL: {e}")
        return []

# ==================== FONCTION RECHERCHE RÉPONSE ====================

def find_answer(question):
    # D'abord, cherche dans MySQL
    mysql_answer = search_in_mysql(question)
    if mysql_answer:
        return mysql_answer
    
    # Utilise l'IA pour classifier l'intention
    intent, confidence = intent_classifier.predict(question)
    
    print(f"🎯 IA: '{question}' → {intent} (confiance: {confidence:.2f})")
    
    # Réponses basées sur l'intention (fallback)
    if intent == "horaires":
        return "🕒 **Horaires des services**\n\n• 📚 Bibliothèque: 8h-20h (Lun-Ven), 9h-17h (Sam)\n• 🍽️ Restaurant U: 11h30-14h, 18h-20h (Lun-Ven)\n• 🏫 Scolarité: 9h-17h (Lun-Ven)\n• 🏀 Sport: 7h-22h (Lun-Sam), 8h-20h (Dim)"
    
    elif intent == "contacts":
        return "📞 **Contacts des services**\n\n• 🏫 Scolarité: 01.53.90.15.20\n• 📚 Bibliothèque: 01.53.90.15.30\n• 🍽️ Restaurant: 01.53.90.15.40\n• 🏥 Médical: 01.53.90.15.50"
    
    elif intent == "formations":
        return "🎓 **Formations disponibles**\n\n• 💻 Data Science (3 ans) - Analyse de données, Machine Learning\n• 🔒 Cybersécurité (3 ans) - Protection des systèmes, Ethical Hacking\n• 📊 Management Digital (3 ans) - Gestion de projet, Marketing digital"
    
    elif intent == "salutation":
        return "👋 **Bonjour !** Je suis votre assistant campus ESIC. 🤖\n\nJe peux vous aider avec :\n• 🕒 Les horaires des services\n• 📞 Les contacts et coordonnées\n• 🎓 Les formations disponibles\n• 🛠️ Les services campus\n\nQue souhaitez-vous savoir ?"
    
    elif intent == "remerciement":
        return "😊 **Je vous en prie !** N'hésitez pas si vous avez d'autres questions.\n\nBonne journée sur le campus ! 🌟"
    
    elif intent == "services":
        return "🛠️ **Services Campus**\n\n• 📡 Wi-Fi: Campus-ESIC (numéro étudiant)\n• 🎫 Carte étudiante: Service scolarité\n• 💼 Stages & Alternance: Bureau 105\n• 🏥 Service médical: Bâtiment E"
    
    else:
        return "🤔 **Je n'ai pas bien compris...**\n\nJe peux vous aider avec :\n• Les horaires d'ouverture 🕒\n• Les contacts des services 📞\n• Les formations disponibles 🎓\n• Les services campus 🛠️\n\nExemple : 'Quels sont les horaires de la bibliothèque ?'"

# ==================== ROUTES API ====================

@app.route('/api/ask', methods=['POST'])
@limiter.limit("10 per minute")
def ask_question():
    # 1. VÉRIFICATION DES DONNÉES
    if not request.json or 'question' not in request.json:
        return jsonify({
            'error': 'Données invalides',
            'message': 'Le champ "question" est requis'
        }), 400
    
    # 2. RÉCUPÉRATION ET NETTOYAGE
    user_question = request.json.get('question', '').strip()
    
    # 3. VÉRIFICATION QUESTION VIDE
    if len(user_question) == 0:
        return jsonify({
            'error': 'Question vide',
            'message': 'Veuillez poser une question'
        }), 400
    
    # 4. VÉRIFICATION LONGUEUR
    if len(user_question) > 500:
        return jsonify({
            'error': 'Question trop longue',
            'message': 'La question ne doit pas dépasser 500 caractères'
        }), 400
    
    # 5. PROTECTION ANTI-PIRATES
    dangerous_patterns = ['<script>', 'javascript:', 'onload=', 'onerror=', 'eval(', 'document.cookie']
    if any(pattern in user_question.lower() for pattern in dangerous_patterns):
        return jsonify({
            'error': 'Question bloquée',
            'message': 'Contenu potentiellement dangereux détecté'
        }), 403
    
    # 6. TRAITEMENT NORMAL
    response = find_answer(user_question)
    save_conversation(user_question, response)
    
    return jsonify({
        'question': user_question,
        'answer': response,
        'timestamp': datetime.now().strftime('%H:%M')
    })

@app.route('/api/conversations', methods=['GET'])
def get_conversations():
    conversations = load_conversations()
    return jsonify(conversations)

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    try:
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Base de données indisponible"})
            
        cursor = conn.cursor()
        
        # Nombre total de questions
        cursor.execute("SELECT COUNT(*) FROM conversations")
        total_questions = cursor.fetchone()[0]
        
        # Répartition des intentions
        cursor.execute("SELECT intent, COUNT(*) FROM conversations GROUP BY intent")
        intent_results = cursor.fetchall()
        intent_distribution = {intent: count for intent, count in intent_results}
        
        # Top 5 des questions récentes
        cursor.execute("SELECT question FROM conversations ORDER BY timestamp DESC LIMIT 5")
        top_questions = [row[0] for row in cursor.fetchall()]
        
        # Nombre de réponses dans la base de connaissances
        cursor.execute("SELECT COUNT(*) FROM knowledge_base")
        knowledge_count = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "total_questions": total_questions,
            "intent_distribution": intent_distribution,
            "top_questions": top_questions,
            "knowledge_base_count": knowledge_count,
            "ai_status": "active",
            "database": "MySQL"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route('/api/health', methods=['GET'])
def health_check():
    # Test de la connexion MySQL
    mysql_status = "✅ Connecté" if get_db_connection() else "❌ Erreur"
    
    return jsonify({
        "status": "OK", 
        "message": "Chatbot ESIC opérationnel avec IA et MySQL!",
        "version": "3.0",
        "ai_loaded": intent_classifier.is_trained,
        "security": "activée",
        "database": mysql_status
    })

@app.route('/api/intents', methods=['GET'])
def get_intents():
    """Retourne la liste des intentions reconnues par l'IA"""
    intents = [intent['tag'] for intent in intent_classifier.intents_data.get('intents', [])]
    return jsonify({
        "intents": intents,
        "count": len(intents)
    })

# ==================== ROUTES SÉCURITÉ ====================

@app.route('/api/security/info', methods=['GET'])
def security_info():
    return jsonify({
        "security_status": "🛡️ ACTIVÉE",
        "rate_limits": {
            "/api/ask": "10 requêtes par minute",
            "global": "200 par jour, 50 par heure"
        },
        "protections": [
            "Rate limiting anti-spam",
            "Validation des inputs", 
            "Protection XSS",
            "Limite de longueur (500 caractères max)",
            "Base de données MySQL sécurisée"
        ]
    })

@app.route('/api/security/test', methods=['GET'])
@limiter.limit("5 per minute")
def security_test():
    return jsonify({
        "message": "✅ Test de sécurité réussi",
        "feature": "Rate limiting fonctionnel",
        "limit": "5 requêtes/minute sur cet endpoint",
        "timestamp": datetime.now().isoformat()
    })

# ==================== MIDDLEWARE DE SÉCURITÉ ====================

@app.after_request
def add_security_headers(response):
    """Ajoute des en-têtes de sécurité HTTP"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    return response

# ==================== LANCEMENT ====================

if __name__ == '__main__':
    print("=" * 60)
    print("🗃️  BASE DE DONNÉES MYSQL CONNECTÉE")
    print("🚀 CHATBOT ESIC AVEC IA & MYSQL - SERVEUR DÉMARRÉ")
    print("=" * 60)
    print("📍 URL: http://localhost:5000")
    print("🤖 IA: Classification d'intentions activée")
    print("🗃️  MySQL: Base de connaissances intégrée")
    print("🔒 Sécurité: Rate limiting, validation, anti-XSS")
    print("📊 Analytics: Dashboard MySQL")
    print("=" * 60)
    app.run(debug=True, port=5000) 