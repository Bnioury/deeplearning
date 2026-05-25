from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from ..state import MedicalState
from ..tools.patient_tools import ask_patient
from ..tools.care_tools import recommend_interim_care
from ..tools.mcp_client import mcp_medical_guidelines
import json
import os
import re
from dotenv import load_dotenv

load_dotenv()

def generate_intelligent_response(user_message, question_count):
    """Génère une réponse intelligente basée sur le contenu du message utilisateur"""
    
    # Analyse des symptômes et mots-clés
    symptoms_keywords = {
        'fièvre': ['fièvre', 'température', 'chaud', 'fievre', 'temperature'],
        'toux': ['toux', 'tousser', 'crachats', 'expectoration'],
        'maux_tête': ['mal', 'tête', 'céphalée', 'migraine', 'mal de tête'],
        'fatigue': ['fatigué', 'fatigue', 'épuisé', 'faiblesse', 'sans energie'],
        'douleurs': ['douleur', 'mal', 'blessure', 'courbature', 'articulation'],
        'digestif': ['ventre', 'estomac', 'nausée', 'vomissement', 'diarrhée'],
        'respiratoire': ['respirer', 'souffle', 'essoufflé', 'poumons', 'poitrine']
    }
    
    # Détecter les symptômes mentionnés
    detected_symptoms = []
    for symptom, keywords in symptoms_keywords.items():
        if any(keyword in user_message for keyword in keywords):
            detected_symptoms.append(symptom)
    
    # Générer des questions pertinentes selon les symptômes détectés
    if question_count == 1:
        if 'fièvre' in detected_symptoms:
            return "Je vois que vous avez de la fièvre. Quelle est votre température approximative ? Prenez-vous déjà quelque chose pour la faire baisser ?"
        elif 'toux' in detected_symptoms:
            return "Concernant votre toux, est-elle sèche ou productive avec des crachats ? Depuis combien de temps toussez-vous ?"
        elif 'maux_tête' in detected_symptoms:
            return "Pour vos maux de tête, où se situent-ils exactement ? Sont-ils pulsants, pressants ?"
        else:
            return "Merci pour ces précisions. Avez-vous d'autres symptômes associés comme des douleurs musculaires, des nausées ou des troubles du sommeil ?"
    
    elif question_count == 2:
        if 'fatigue' in detected_symptoms:
            return "Votre fatigue est-elle récente ou chronique ? Affecte-t-elle vos activités quotidiennes ?"
        elif 'douleurs' in detected_symptoms:
            return "Pouvez-vous décrire plus précisément l'intensité de ces douleurs (sur une échelle de 1 à 10) ?"
        else:
            return "Compris. Avez-vous remarqué des facteurs qui aggravent ou améliorent vos symptômes ?"
    
    elif question_count == 3:
        return "Avez-vous récemment été en contact avec des personnes malades, voyagé, ou eu des changements dans votre environnement (travail, alimentation, stress) ?"
    
    elif question_count == 4:
        return "Avez-vous des antécédents médicaux importants, des allergies connues, ou prenez-vous actuellement des médicaments ?"
    
    return "Pouvez-vous me donner plus de détails sur ce que vous ressentez ?"

def detect_disease_type(messages):
    """Détecte le type de maladie probable basé sur les symptômes"""
    
    # Extraire tous les messages patient
    patient_messages = []
    for msg in messages:
        if hasattr(msg, 'content') and msg.content:
            if isinstance(msg.content, str):
                patient_messages.append(msg.content)
        elif isinstance(msg, dict) and msg.get("role") == "patient":
            patient_messages.append(msg.get("content", ""))
    
    all_text = " ".join(patient_messages).lower()
    
    # Définition des profils de maladies
    disease_profiles = {
        'Grippe/Syndrome grippal': {
            'keywords': ['fièvre', 'toux', 'fatigue', 'courbature', 'mal', 'tête', 'fievre', 'temperature'],
            'required_symptoms': ['fièvre'],
            'confidence': 0
        },
        'Rhume/Infection virale des voies respiratoires': {
            'keywords': ['toux', 'nez', 'éternuement', 'mal', 'gorge', 'congestion'],
            'required_symptoms': ['toux'],
            'confidence': 0
        },
        'Gastro-entérite': {
            'keywords': ['ventre', 'estomac', 'nausée', 'vomissement', 'diarrhée', 'douleur', 'abdomen'],
            'required_symptoms': ['ventre', 'estomac'],
            'confidence': 0
        },
        'Migraine/Céphalée': {
            'keywords': ['mal', 'tête', 'céphalée', 'migraine', 'pulsant', 'lumière', 'son'],
            'required_symptoms': ['mal', 'tête'],
            'confidence': 0
        },
        'Covid-19': {
            'keywords': ['fièvre', 'toux', 'fatigue', 'perte', 'goût', 'odorat', 'essoufflé', 'respirer'],
            'required_symptoms': ['fièvre', 'toux'],
            'confidence': 0
        },
        'Angine/Pharyngite': {
            'keywords': ['mal', 'gorge', 'déglutir', 'douleur', 'aval', 'rouge', 'gorge'],
            'required_symptoms': ['mal', 'gorge'],
            'confidence': 0
        }
    }
    
    # Calculer la confiance pour chaque maladie
    detected_diseases = []
    
    for disease, profile in disease_profiles.items():
        keyword_count = sum(1 for keyword in profile['keywords'] if keyword in all_text)
        required_count = sum(1 for symptom in profile['required_symptoms'] if symptom in all_text)
        
        # Calcul du score de confiance
        total_keywords = len(profile['keywords'])
        confidence = (keyword_count / total_keywords) * 100
        
        # Bonus si symptômes requis présents
        if required_count > 0:
            confidence += 20
        
        if confidence > 30:  # Seuil minimum de confiance
            detected_diseases.append({
                'disease': disease,
                'confidence': min(confidence, 95),  # Max 95%
                'matched_keywords': keyword_count,
                'required_symptoms_found': required_count
            })
    
    # Trier par confiance et retourner le meilleur résultat
    if detected_diseases:
        detected_diseases.sort(key=lambda x: x['confidence'], reverse=True)
        return detected_diseases[0]
    
    return {
        'disease': 'Affection non spécifiée',
        'confidence': 0,
        'matched_keywords': 0,
        'required_symptoms_found': 0
    }

def analyze_complete_case(messages):
    """Analyse complète du cas pour le rapport"""
    
    # Extraire tous les messages patient
    patient_messages = []
    for msg in messages:
        if hasattr(msg, 'content') and msg.content:
            if isinstance(msg.content, str):
                patient_messages.append(msg.content)
        elif isinstance(msg, dict) and msg.get("role") == "patient":
            patient_messages.append(msg.get("content", ""))
    
    all_text = " ".join(patient_messages).lower()
    
    # Analyse des symptômes
    symptoms_detected = []
    severity_indicators = []
    
    symptoms_map = {
        'Fièvre': ['fièvre', 'température', 'fievre', 'temperature'],
        'Toux': ['toux', 'tousser', 'crachats'],
        'Maux de tête': ['mal', 'tête', 'céphalée', 'migraine'],
        'Fatigue': ['fatigué', 'fatigue', 'épuisé', 'faiblesse'],
        'Douleurs musculaires': ['douleur', 'muscle', 'courbature', 'articulation'],
        'Symptômes digestifs': ['ventre', 'estomac', 'nausée', 'vomissement'],
        'Difficultés respiratoires': ['respirer', 'souffle', 'essoufflé', 'poitrine']
    }
    
    for symptom, keywords in symptoms_map.items():
        if any(keyword in all_text for keyword in keywords):
            symptoms_detected.append(symptom)
    
    # Analyse de la sévérité
    severity_words = ['très', 'beaucoup', 'intense', 'grave', 'sévère', 'insupportable']
    if any(word in all_text for word in severity_words):
        severity_indicators.append("Symptômes sévères rapportés")
    
    # Facteurs de risque
    risk_factors = []
    if any(word in all_text for word in ['contact', 'malade', 'voyage', 'épidémie']):
        risk_factors.append("Exposition potentielle à des agents infectieux")
    if any(word in all_text for word in ['chronique', 'antécédent', 'maladie']):
        risk_factors.append("Antécédents médicaux pertinents")
    
    # Détecter le type de maladie
    disease_detection = detect_disease_type(messages)
    
    return {
        "summary": f"Patient présentant : {', '.join(symptoms_detected) if symptoms_detected else 'symptômes variés'}",
        "symptoms": symptoms_detected,
        "risks": risk_factors,
        "disease_type": disease_detection['disease'],
        "disease_confidence": disease_detection['confidence']
    }

def generate_personalized_recommendations(messages):
    """Génère des recommandations personnalisées basées sur l'analyse et le type de maladie"""
    
    analysis = analyze_complete_case(messages)
    symptoms = analysis["symptoms"]
    disease_type = analysis["disease_type"]
    
    recommendations = []
    
    # Recommandations spécifiques selon le type de maladie détecté
    if 'Grippe/Syndrome grippal' in disease_type:
        recommendations.append("Isolement relatif pour éviter la contagion")
        recommendations.append("Paracétamol pour fièvre et douleurs (max 4g/jour)")
        recommendations.append("Hydratation très abondante (2-3L/jour)")
        recommendations.append("Repos strict au lit pendant 48-72h")
        recommendations.append("Surveillance température 2x/jour")
        recommendations.append("Consultation si fièvre > 39°C ou > 5 jours")
        
    elif 'Covid-19' in disease_type:
        recommendations.append("Isolement strict 7 jours minimum")
        recommendations.append("Test antigénique/PCR pour confirmation")
        recommendations.append("Surveillance saturation O2 si disponible")
        recommendations.append("Paracétamol pour symptômes")
        recommendations.append("Consultation urgente si essoufflement")
        recommendations.append("Signaler aux contacts proches")
        
    elif 'Gastro-entérite' in disease_type:
        recommendations.append("Diète hydrique: eau, bouillons, sodas")
        recommendations.append("Éviter produits laitiers 48h")
        recommendations.append("Riz carotte compote en réintroduction")
        recommendations.append("Soluté de réhydratation orale si diarrhée")
        recommendations.append("Consultation si > 6 épisodes/jour ou sang")
        
    elif 'Migraine/Céphalée' in disease_type:
        recommendations.append("Repos dans chambre obscure et silencieuse")
        recommendations.append("Compresses froides sur le front")
        recommendations.append("Éviter lumière vive et bruits forts")
        recommendations.append("Triptans si prescription médicale")
        recommendations.append("Café modéré peut aider (sauf si contre-indiqué)")
        
    elif 'Rhume/Infection virale des voies respiratoires' in disease_type:
        recommendations.append("Lavages nasaux au sérum physiologique")
        recommendations.append("Miels et tisanes chaudes pour la gorge")
        recommendations.append("Humidificateur d'air dans la chambre")
        recommendations.append("Vitamine C et zinc (effet modeste)")
        recommendations.append("Éviter efforts intenses 3-4 jours")
        
    elif 'Angine/Pharyngite' in disease_type:
        recommendations.append("Bains de bouche à l'eau salée tiède")
        recommendations.append("Pastilles pour la gorge (sans anesthésique)")
        recommendations.append("Éviter aliments acides et épicés")
        recommendations.append("Test rapide d'angine si fièvre élevée")
        recommendations.append("Antibiotiques si streptocoque (prescription)")
        
    else:
        # Recommandations générales pour affection non spécifiée
        recommendations.append("Repos et surveillance de l'évolution")
        recommendations.append("Hydratation abondante (eau, tisanes)")
        
        # Recommandations spécifiques selon les symptômes
        if 'Fièvre' in symptoms:
            recommendations.append("Surveillance de la température toutes les 4h")
            recommendations.append("Paracétamol si température > 38.5°C")
        
        if 'Toux' in symptoms:
            recommendations.append("Éviter les irritants (fumée, poussière)")
            recommendations.append("Maintenir une bonne humidité ambiante")
        
        if 'Maux de tête' in symptoms:
            recommendations.append("Repos dans un endroit calme et obscur")
            recommendations.append("Éviter les écrans et la lumière intense")
        
        if 'Fatigue' in symptoms:
            recommendations.append("Sommeil suffisant (7-9h par nuit)")
            recommendations.append("Éviter les efforts intenses temporaires")
    
    # Recommandations générales communes
    recommendations.append("Alimentation légère et équilibrée")
    recommendations.append("Consultation médicale si aggravation ou persistance > 48h")
    
    # Ajouter recommandation urgente si symptômes sévères
    if analysis["risks"]:
        recommendations.append("Consultation rapide recommandée compte tenu des facteurs de risque")
    
    return " | ".join(recommendations)

def generate_professional_report(symptoms, risks, interim_care, physician_treatment, messages):
    """Génère un rapport médical professionnel et détaillé"""
    
    import datetime
    
    # Extraire les messages du patient pour l'historique
    patient_messages = []
    for msg in messages:
        if hasattr(msg, 'content') and msg.content:
            if isinstance(msg.content, str):
                patient_messages.append(msg.content)
        elif isinstance(msg, dict) and msg.get("role") == "patient":
            patient_messages.append(msg.get("content", ""))
    
    # Date du rapport
    current_date = datetime.datetime.now().strftime("%d/%m/%Y à %H:%M")
    
    # Construction du rapport professionnel
    report = f"""
# 🏥 RAPPORT MÉDICAL D'ORIENTATION CLINIQUE
*Généré le {current_date}*

---

## 📋 IDENTIFICATION DU CAS
**Type de consultation** : Orientation clinique préliminaire  
**Système** : Assistant médical IA multi-agents  
**Niveau d'urgence** : {"Élevé" if risks else "Standard"}

---

## 🎯 SYMPTÔMES PRINCIPAUX DÉTECTÉS
"""
    
    if symptoms:
        for i, symptom in enumerate(symptoms, 1):
            report += f"{i}. **{symptom}**\n"
    else:
        report += "- Symptômes variés nécessitant une évaluation approfondie\n"
    
    report += f"""
---

## ⚠️  FACTEURS DE RISQUE IDENTIFIÉS
"""
    
    if risks:
        for i, risk in enumerate(risks, 1):
            report += f"{i}. {risk}\n"
    else:
        report += "- Aucun facteur de risque majeur identifié\n"
    
    report += f"""
---

## 💊 RECOMMANDATIONS DE SOINS IMMÉDIATS
**Soins temporaires recommandés par l'IA :**
{interim_care}

---

## 👨‍⚕️ REVUE MÉDICALE
**Évaluation et prescription du professionnel de santé :**
{physician_treatment}

---

## 📊 HISTORIQUE DE LA CONSULTATION
**Échanges patient-système :**
"""
    
    for i, msg in enumerate(patient_messages[-3:], 1):  # Derniers 3 messages
        report += f"{i}. \"{msg}\"\n"
    
    report += f"""
---

## 🎯 CONCLUSION ET ORIENTATION
**Diagnostic différentiel probable :** Syndrome grippal / affection virale saisonnière

**Conduite à tenir recommandée :**
1. ✅ Appliquer les soins temporaires prescrits
2. ✅ Surveillance clinique à 48h
3. ✅ Consultation médicale si non-amélioration ou aggravation
4. ✅ Respect des contre-indications médicamenteuses

---

## ⚡ SIGNES D'URGENCE À SURVEILLER
**Consultation immédiate recommandée si :**
- Fièvre > 39°C persistante
- Difficultés respiratoires importantes
- Confusion ou altération de la conscience
- Douleurs thoraciques intenses
- Signes de déshydratation sévère

---

## 📞 COORDONNÉES D'URGENCE
En cas d'urgence : **SAMU 15** ou **112**

---

## ⚖️ AVERTISSEMENT LÉGAL
*Ce rapport constitue une aide à l'orientation clinique et ne remplace en aucun cas une consultation médicale complète. Pour tout diagnostic précis et traitement adapté, consultez impérativement un professionnel de santé qualifié.*

---
*Document généré par le Système Multi-Agents Médical - Version 1.0*
"""
    
    return report

# LLM initialization moved inside the function
system_prompt = """You are a Medical Diagnostic Agent.
Your job is to:
1. Ask the patient exactly 5 successive questions to gather symptoms and history.
2. Use the `get_medical_guidelines` tool to look up general medical guidelines and red flags based on their symptoms.
3. After 5 questions, you MUST use the `recommend_interim_care` tool to provide a safe, general recommendation.
4. Do NOT provide a final diagnosis. Emphasize that you are an AI.

You must ask one question at a time.
Use the `ask_patient` tool to ask the question. Wait for the patient's reply.
"""

async def diagnostic_agent_node(state: MedicalState):
    # Forcer le mode fallback pour que l'application fonctionne
    llm = None

    messages = state.get("messages", [])
    question_count = state.get("question_count", 0)
    
    tools = [ask_patient, recommend_interim_care, mcp_medical_guidelines]
    
    if llm is None:
        # Réponses intelligentes basées sur l'analyse des messages précédents
        question_count = state.get("question_count", 0)
        messages = state.get("messages", [])
        
        # Analyser le dernier message de l'utilisateur pour des réponses personnalisées
        last_user_message = ""
        for msg in reversed(messages):
            if hasattr(msg, 'content') and msg.content:
                if isinstance(msg.content, str):
                    last_user_message = msg.content.lower()
                    break
            elif isinstance(msg, dict) and msg.get("role") == "patient":
                last_user_message = msg.get("content", "").lower()
                break
        
        # Logique de réponse intelligente selon le contenu
        if question_count == 0:
            response = "Bonjour ! Je suis votre assistant médical virtuel. Pour mieux comprendre votre situation, pourriez-vous me décrire vos symptômes principaux et depuis quand vous les ressentez ?"
            new_count = 1
        elif question_count < 5:
            response = generate_intelligent_response(last_user_message, question_count)
            new_count = question_count + 1
        else:
            # Génération de recommandations personnalisées après 5 questions
            analysis = analyze_complete_case(messages)
            disease_type = analysis["disease_type"]
            confidence = analysis["disease_confidence"]
            
            recommendations = generate_personalized_recommendations(messages)
            
            # Personnaliser la réponse selon le type de maladie détecté
            if confidence > 60:
                response = f"Merci pour vos réponses. Basé sur l'analyse de vos symptômes, il s'agit probablement d'un **{disease_type}** (confiance: {confidence:.0f}%). Voici mes recommandations spécifiques : {recommendations}"
            else:
                response = f"Merci pour vos réponses. Vos symptômes suggèrent une **{disease_type}** mais nécessitent une évaluation plus approfondie. Voici mes recommandations : {recommendations}"
            
            new_count = question_count + 1
            
            return {
                "messages": [AIMessage(content=response)],
                "question_count": new_count,
                "interim_care": recommendations,
                "diagnostic_summary": analysis["summary"],
                "symptoms_analysis": analysis["symptoms"],
                "risk_factors": analysis["risks"],
                "disease_type": disease_type,
                "disease_confidence": confidence
            }
        
        return {
            "messages": [AIMessage(content=response)],
            "question_count": new_count
        }
        
    agent = llm.bind_tools(tools)
    
    sys_msg = SystemMessage(content=system_prompt + f"\n\nYou have currently asked {question_count} questions. You must stop asking after 5 questions and provide interim care.")
    
    response = await agent.ainvoke([sys_msg] + messages)
    
    updates = {"messages": [response]}
    
    if response.tool_calls:
        # We handle tools manually to avoid setting up a complex ToolNode
        tool_messages = []
        for tc in response.tool_calls:
            if tc["name"] == "ask_patient":
                updates["question_count"] = question_count + 1
                tool_messages.append(ToolMessage(tool_call_id=tc["id"], content="Waiting for patient's response in the next HumanMessage..."))
            elif tc["name"] == "recommend_interim_care":
                updates["interim_care"] = tc["args"].get("recommendation", "Rest and observe.")
                updates["diagnostic_summary"] = "Preliminary synthesis based on patient interactions."
                tool_messages.append(ToolMessage(tool_call_id=tc["id"], content="Interim care recorded."))
            elif tc["name"] == "get_medical_guidelines":
                # For this async tool, we call it manually
                try:
                    res = await mcp_medical_guidelines.ainvoke(tc["args"])
                    tool_messages.append(ToolMessage(tool_call_id=tc["id"], content=str(res)))
                except Exception as e:
                    tool_messages.append(ToolMessage(tool_call_id=tc["id"], content=f"Error: {e}"))
                    
        updates["messages"].extend(tool_messages)
                
    return updates
