-- ==========================================
-- BASE DE DONNÉES CHATBOT CAMPUS - VERSION SIMPLIFIÉE
-- ==========================================

-- Créer la base de données si elle n'existe pas
CREATE DATABASE IF NOT EXISTS chatbot_campus;
USE chatbot_campus;

-- ==================== TABLE DES CONVERSATIONS ====================
CREATE TABLE IF NOT EXISTS conversations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    intent VARCHAR(50) NOT NULL DEFAULT 'general',
    confidence FLOAT DEFAULT 0.0,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    user_ip VARCHAR(45)
);

-- ==================== TABLE BASE DE CONNAISSANCES ====================
CREATE TABLE IF NOT EXISTS knowledge_base (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category VARCHAR(100) NOT NULL,
    question_pattern VARCHAR(255) NOT NULL,
    answer TEXT NOT NULL
);

-- ==================== INSÉRER LES DONNÉES DE BASE ====================

-- HORAIRES
INSERT INTO knowledge_base (category, question_pattern, answer) VALUES
('horaires', 'bibliothèque', '📚 **Bibliothèque**\nLundi-vendredi: 8h-20h\nSamedi: 9h-17h\nDimanche: Fermé\n\n📍 Bâtiment A, Rez-de-chaussée'),
('horaires', 'resto', '🍽️ **Restaurant Universitaire**\nLundi-vendredi: 11h30-14h, 18h-20h\nWeek-end: Fermé\n\n📍 Bâtiment B, 1er étage'),
('horaires', 'scolarité', '🏫 **Service scolarité**\nLundi-vendredi: 9h-17h\nFermé entre 12h-13h30\n\n📍 Bâtiment C, Bureau 102'),
('horaires', 'sport', '🏀 **Complexe sportif**\nLundi-samedi: 7h-22h\nDimanche: 8h-20h\n\n📍 Bâtiment D');

-- CONTACTS
INSERT INTO knowledge_base (category, question_pattern, answer) VALUES
('contacts', 'scolarité', '📞 **Service scolarité**\nTél: 01.53.90.15.20\nEmail: scolarite@campus.edu\n📍 Bâtiment C, Bureau 102'),
('contacts', 'bibliothèque', '📚 **Bibliothèque**\nTél: 01.53.90.15.30\nEmail: bibliotheque@campus.edu\n📍 Bâtiment A, RDC'),
('contacts', 'resto', '🍽️ **Restaurant U**\nTél: 01.53.90.15.40\nEmail: restaurant@campus.edu\n📍 Bâtiment B, 1er étage'),
('contacts', 'santé', '🏥 **Service médical**\nTél: 01.53.90.15.50\nUrgences: 01.53.90.15.51\n📍 Bâtiment E, Bureau 201');

-- FORMATIONS
INSERT INTO knowledge_base (category, question_pattern, answer) VALUES
('formations', 'data science', '💻 **Data Science**\nDurée: 3 ans\nDébouchés: Data Analyst, Data Scientist, ML Engineer\nContact: dr.dubois@campus.edu\n📍 Département Informatique'),
('formations', 'cybersécurité', '🔒 **Cybersécurité**\nDurée: 3 ans\nDébouchés: Pentester, Security Analyst, SOC\nContact: dr.martin@campus.edu\n📍 Département Sécurité'),
('formations', 'management', '📊 **Management Digital**\nDurée: 3 ans\nDébouchés: Chef de projet, Digital Manager\nContact: dr.leroy@campus.edu\n📍 Département Gestion');

-- SERVICES
INSERT INTO knowledge_base (category, question_pattern, answer) VALUES
('services', 'wifi', '📡 **Wi-Fi Campus**\n\nSSID: `Campus-ESIC`\nLogin: votre numéro étudiant\nMot de passe: votre date de naissance (JJMMAAAA)\n\n📍 Couverture: Tout le campus\n🔄 Réinitialisation: service informatique, bâtiment F'),
('services', 'carte étudiante', '🎫 **Carte étudiante**\n\nÀ retirer au: Service scolarité\nDocuments requis: Photo d''identité, justificatif d''inscription\nValidité: 1 an (renouvelable)\n\n📍 Bâtiment C, Bureau 102\n⏰ Délai: 48h après inscription'),
('services', 'stage', '💼 **Stages & Alternance**\n\nService dédié: stages@campus.edu\nConventions: Disponibles en ligne sur l''ENT\nAccompagnement: CV, lettres de motivation, entretiens\n\n📍 Bâtiment C, Bureau 105\n📞 01.53.90.15.60');

-- ==================== MESSAGE DE CONFIRMATION ====================
SELECT '✅ Base de données créée avec succès!' as message;
SELECT '📊 Tables créées: conversations, knowledge_base' as details;
SELECT COUNT(*) as 'Nombre de réponses chargées' FROM knowledge_base;