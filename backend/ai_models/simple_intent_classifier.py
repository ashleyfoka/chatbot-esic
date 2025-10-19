import json
import re
import os

class SimpleIntentClassifier:
    def __init__(self):
        self.intents_data = {}
        self.is_trained = False
        
    def load_training_data(self):
        """Charge les données d'entraînement depuis le fichier JSON"""
        try:
            with open('ai_models/training_data/intents.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.intents_data = data
            print(f"✅ Données IA chargées: {len(data['intents'])} intentions")
            return True
            
        except Exception as e:
            print(f"❌ Erreur chargement données IA: {e}")
            return False
    
    def train(self):
        """'Entraîne' le modèle (juste charge les données)"""
        self.is_trained = self.load_training_data()
        return self.is_trained
    
    def preprocess_text(self, text):
        """Nettoie et prépare le texte"""
        if not isinstance(text, str):
            return ""
        
        # Convertir en minuscules
        text = text.lower()
        
        # Supprimer la ponctuation
        text = re.sub(r'[^\w\s]', ' ', text)
        
        # Supprimer les espaces multiples
        text = ' '.join(text.split())
        
        return text
    
    def predict(self, text):
        """Prédit l'intention d'un texte avec une méthode simple"""
        if not self.is_trained:
            return self.fallback_predict(text), 0.9
        
        processed_text = self.preprocess_text(text)
        
        best_intent = "general"
        best_score = 0
        
        # Vérifie chaque intention
        for intent in self.intents_data['intents']:
            score = 0
            
            # Vérifie chaque pattern de cette intention
            for pattern in intent['patterns']:
                processed_pattern = self.preprocess_text(pattern)
                
                # Si un mot du pattern est dans la question
                pattern_words = processed_pattern.split()
                for word in pattern_words:
                    if len(word) > 2 and word in processed_text:  # Évite les mots trop courts
                        score += 1
            
            # Normalise le score
            total_patterns = len(intent['patterns'])
            final_score = score / max(total_patterns, 1)
            
            if final_score > best_score:
                best_score = final_score
                best_intent = intent['tag']
        
        # Si score trop bas, utilise la méthode de secours
        if best_score < 0.3:
            return self.fallback_predict(text), 0.8
        
        confidence = min(best_score, 0.95)
        
        print(f"🎯 IA: '{text}' → {best_intent} (confiance: {confidence:.2f})")
        
        return best_intent, confidence
    
    def fallback_predict(self, text):
        """Méthode de secours améliorée"""
        text_lower = text.lower()
        
        # Vérifie chaque mot-clé avec priorité
        if any(word in text_lower for word in ['bonjour', 'salut', 'hello', 'coucou', 'hey', 'cc', 'slt', 'bjr']):
            return "salutation"
        elif any(word in text_lower for word in ['merci', 'thanks', 'thank you', 'remerci']):
            return "remerciement"
        elif any(word in text_lower for word in ['horaire', 'heure', 'ouvert', 'fermé', '8h', '9h', '17h', '18h', '20h', 'bibliothèque', 'resto', 'scolarité']):
            return "horaires"
        elif any(word in text_lower for word in ['contact', 'téléphone', 'telephone', 'mail', 'email', 'numéro', 'numero', 'joindre', 'appeler']):
            return "contacts"
        elif any(word in text_lower for word in ['formation', 'cours', 'étude', 'data', 'cyber', 'sécurité', 'management', 'gestion']):
            return "formations"
        elif any(word in text_lower for word in ['wifi', 'carte', 'étudiant', 'stage', 'alternance', 'santé', 'medical', 'service']):
            return "services"
        else:
            return "general"

# Test du modèle
if __name__ == "__main__":
    classifier = SimpleIntentClassifier()
    classifier.train()
    
    # Tests
    test_questions = [
        "bonjour",
        "horaires bibliothèque",
        "contact scolarité",
        "formation data science",
        "wifi campus",
        "merci beaucoup"
    ]
    
    for question in test_questions:
        intent, confidence = classifier.predict(question)
        print(f"❓ '{question}' → 🎯 {intent} (confiance: {confidence:.2f})")