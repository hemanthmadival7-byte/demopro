import re
from typing import Dict, List

class GrievanceClassifier:
    """
    AI-powered grievance classifier that analyzes complaint text
    and predicts category, department, priority, and resolution time.
    """
    
    def __init__(self):
        # Define keywords for each category
        self.category_keywords = {
            'Water': [
                'water', 'tap', 'pipe', 'leak', 'drainage', 'sewage', 'plumbing',
                'water supply', 'no water', 'dirty water', 'contaminated',
                'water pressure', 'burst pipe', 'water shortage'
            ],
            'Electricity': [
                'electricity', 'power', 'light', 'electric', 'transformer',
                'power cut', 'no electricity', 'blackout', 'voltage',
                'electric pole', 'wire', 'meter', 'bill', 'connection'
            ],
            'Road': [
                'road', 'street', 'pothole', 'traffic', 'signal', 'crossing',
                'footpath', 'sidewalk', 'bridge', 'highway', 'construction',
                'repair', 'maintenance', 'damaged road', 'bad condition'
            ],
            'Sanitation': [
                'garbage', 'waste', 'trash', 'cleaning', 'sanitation',
                'dustbin', 'collection', 'dirty', 'hygiene', 'toilet',
                'public toilet', 'waste management', 'litter'
            ],
            'Transport': [
                'bus', 'transport', 'vehicle', 'auto', 'taxi', 'metro',
                'train', 'station', 'route', 'schedule', 'fare',
                'public transport', 'rickshaw', 'parking'
            ],
            'Safety': [
                'safety', 'security', 'crime', 'theft', 'robbery', 'violence',
                'harassment', 'police', 'emergency', 'accident', 'fire',
                'dangerous', 'unsafe', 'protection'
            ]
        }
        
        # Department mapping
        self.department_mapping = {
            'Water': 'Water',
            'Electricity': 'Electricity', 
            'Road': 'Road',
            'Sanitation': 'Sanitation',
            'Transport': 'Transport',
            'Safety': 'Safety'
        }
        
        # Priority keywords
        self.priority_keywords = {
            'High': [
                'urgent', 'emergency', 'immediate', 'critical', 'serious',
                'dangerous', 'life threatening', 'accident', 'fire',
                'burst', 'flood', 'no water', 'no electricity', 'theft',
                'crime', 'robbery', 'violence', 'need security'
            ],
            'Medium': [
                'problem', 'issue', 'concern', 'complaint', 'repair',
                'maintenance', 'fix', 'broken', 'damaged', 'not working',
                'collection', 'garbage'
            ],
            'Low': [
                'request', 'suggestion', 'improvement', 'minor', 'small',
                'regularly', 'schedule'
            ]
        }
        
        # Estimated resolution days by category and priority
        self.resolution_days = {
            'Water': {'High': 1, 'Medium': 3, 'Low': 7},
            'Electricity': {'High': 1, 'Medium': 2, 'Low': 5},
            'Road': {'High': 3, 'Medium': 7, 'Low': 15},
            'Sanitation': {'High': 1, 'Medium': 2, 'Low': 5},
            'Transport': {'High': 2, 'Medium': 5, 'Low': 10},
            'Safety': {'High': 1, 'Medium': 1, 'Low': 3}
        }
    
    def preprocess_text(self, text: str) -> str:
        """Clean and preprocess the complaint text."""
        text = text.lower().strip()
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        return text
    
    def calculate_category_scores(self, text: str) -> Dict[str, float]:
        """Calculate relevance scores for each category."""
        scores = {}
        text_words = set(text.split())
        
        for category, keywords in self.category_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in text:
                    # Give higher score for exact phrase matches
                    score += 2
                else:
                    # Check for individual word matches
                    keyword_words = set(keyword.split())
                    matches = len(keyword_words.intersection(text_words))
                    if matches > 0:
                        score += matches / len(keyword_words)
            
            scores[category] = score
        
        return scores
    
    def predict_category(self, text: str) -> str:
        """Predict the most likely category for the complaint."""
        scores = self.calculate_category_scores(text)
        
        if not any(scores.values()):
            # If no keywords match, return a default category
            return 'Road'  # Most common type of complaint
        
        return max(scores, key=scores.get)
    
    def predict_priority(self, text: str) -> str:
        """Predict the priority level of the complaint."""
        text_lower = text.lower()
        
        # Check for high priority keywords first
        for keyword in self.priority_keywords['High']:
            if keyword in text_lower:
                return 'High'
        
        # Check for medium priority keywords
        for keyword in self.priority_keywords['Medium']:
            if keyword in text_lower:
                return 'Medium'
        
        # Default to low priority
        return 'Low'
    
    def get_estimated_resolution_days(self, category: str, priority: str) -> int:
        """Get estimated resolution days based on category and priority."""
        return self.resolution_days.get(category, {}).get(priority, 7)
    
    def classify_complaint(self, complaint_text: str) -> Dict[str, str]:
        """
        Main classification function that analyzes complaint text
        and returns category, department, priority, and estimated resolution time.
        """
        if not complaint_text or not complaint_text.strip():
            return {
                'category': 'Road',
                'department': 'Road',
                'priority': 'Low',
                'estimated_days': 7
            }
        
        # Preprocess text
        processed_text = self.preprocess_text(complaint_text)
        
        # Predict category
        category = self.predict_category(processed_text)
        
        # Map to department
        department = self.department_mapping[category]
        
        # Predict priority
        priority = self.predict_priority(processed_text)
        
        # Get estimated resolution days
        estimated_days = self.get_estimated_resolution_days(category, priority)
        
        return {
            'category': category,
            'department': department,
            'priority': priority,
            'estimated_days': estimated_days
        }
    
    def explain_classification(self, complaint_text: str) -> Dict:
        """
        Provide explanation for the classification decision.
        Useful for debugging and transparency.
        """
        processed_text = self.preprocess_text(complaint_text)
        scores = self.calculate_category_scores(processed_text)
        classification = self.classify_complaint(complaint_text)
        
        return {
            'classification': classification,
            'category_scores': scores,
            'matched_keywords': self._get_matched_keywords(processed_text),
            'reasoning': self._generate_reasoning(processed_text, classification)
        }
    
    def _get_matched_keywords(self, text: str) -> Dict[str, List[str]]:
        """Get keywords that matched for each category."""
        matched = {}
        
        for category, keywords in self.category_keywords.items():
            category_matches = []
            for keyword in keywords:
                if keyword in text:
                    category_matches.append(keyword)
            if category_matches:
                matched[category] = category_matches
        
        return matched
    
    def _generate_reasoning(self, text: str, classification: Dict) -> str:
        """Generate human-readable reasoning for the classification."""
        matched_keywords = self._get_matched_keywords(text)
        category = classification['category']
        priority = classification['priority']
        
        reasoning = f"Classified as '{category}' category "
        
        if category in matched_keywords:
            keywords = ', '.join(matched_keywords[category][:3])  # Show first 3 matches
            reasoning += f"based on keywords: {keywords}. "
        
        reasoning += f"Priority set to '{priority}' "
        
        # Add priority reasoning
        priority_matches = []
        for keyword in self.priority_keywords[priority]:
            if keyword in text.lower():
                priority_matches.append(keyword)
        
        if priority_matches:
            reasoning += f"due to keywords: {', '.join(priority_matches[:2])}."
        else:
            reasoning += "as default level."
        
        return reasoning

# Test the classifier
if __name__ == "__main__":
    classifier = GrievanceClassifier()
    
    # Test cases
    test_complaints = [
        "There is no water supply in our area for the past 3 days. This is urgent!",
        "The road has big potholes and needs immediate repair",
        "Electricity meter is not working properly",
        "Garbage is not being collected from our street",
        "Bus service is very irregular on this route",
        "There was a theft in our neighborhood last night"
    ]
    
    print("Testing AI Classifier:")
    print("=" * 50)
    
    for complaint in test_complaints:
        result = classifier.classify_complaint(complaint)
        explanation = classifier.explain_classification(complaint)
        
        print(f"\nComplaint: {complaint}")
        print(f"Category: {result['category']}")
        print(f"Department: {result['department']}")
        print(f"Priority: {result['priority']}")
        print(f"Estimated Days: {result['estimated_days']}")
        print(f"Reasoning: {explanation['reasoning']}")
        print("-" * 30)