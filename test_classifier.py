#!/usr/bin/env python3
"""
Test script for the AI Grievance Classifier
Run this to verify the AI classification logic works correctly
"""

from ai_classifier import GrievanceClassifier

def test_classifier():
    """Test the AI classifier with various complaint scenarios"""
    
    classifier = GrievanceClassifier()
    
    # Test cases with expected results
    test_cases = [
        {
            'complaint': 'There is no water supply in our area for the past 3 days. This is urgent!',
            'expected_category': 'Water',
            'expected_priority': 'High'
        },
        {
            'complaint': 'The road has big potholes and needs immediate repair',
            'expected_category': 'Road',
            'expected_priority': 'High'
        },
        {
            'complaint': 'Electricity meter is not working properly, please fix it',
            'expected_category': 'Electricity',
            'expected_priority': 'Medium'
        },
        {
            'complaint': 'Garbage is not being collected from our street regularly',
            'expected_category': 'Sanitation',
            'expected_priority': 'Medium'
        },
        {
            'complaint': 'Bus service is very irregular on this route, suggestion to improve',
            'expected_category': 'Transport',
            'expected_priority': 'Low'
        },
        {
            'complaint': 'There was a theft in our neighborhood last night, need security',
            'expected_category': 'Safety',
            'expected_priority': 'High'
        },
        {
            'complaint': 'Street light is not working, minor issue but needs attention',
            'expected_category': 'Electricity',
            'expected_priority': 'Low'
        },
        {
            'complaint': 'Water pipe burst on main road causing flood, emergency situation',
            'expected_category': 'Water',
            'expected_priority': 'High'
        }
    ]
    
    print("🤖 Testing AI Grievance Classifier")
    print("=" * 60)
    
    correct_predictions = 0
    total_tests = len(test_cases)
    
    for i, test_case in enumerate(test_cases, 1):
        complaint = test_case['complaint']
        expected_category = test_case['expected_category']
        expected_priority = test_case['expected_priority']
        
        # Get AI prediction
        result = classifier.classify_complaint(complaint)
        explanation = classifier.explain_classification(complaint)
        
        # Check if predictions match expectations
        category_correct = result['category'] == expected_category
        priority_correct = result['priority'] == expected_priority
        
        if category_correct and priority_correct:
            correct_predictions += 1
            status = "✅ PASS"
        else:
            status = "❌ FAIL"
        
        print(f"\nTest {i}: {status}")
        print(f"Complaint: {complaint}")
        print(f"Expected: {expected_category} | {expected_priority}")
        print(f"Predicted: {result['category']} | {result['priority']}")
        print(f"Department: {result['department']}")
        print(f"Est. Days: {result['estimated_days']}")
        print(f"Reasoning: {explanation['reasoning']}")
        
        if not category_correct:
            print(f"❌ Category mismatch: expected {expected_category}, got {result['category']}")
        if not priority_correct:
            print(f"❌ Priority mismatch: expected {expected_priority}, got {result['priority']}")
        
        print("-" * 60)
    
    # Summary
    accuracy = (correct_predictions / total_tests) * 100
    print(f"\n📊 Test Results Summary:")
    print(f"Total Tests: {total_tests}")
    print(f"Correct Predictions: {correct_predictions}")
    print(f"Accuracy: {accuracy:.1f}%")
    
    if accuracy >= 80:
        print("🎉 AI Classifier is working well!")
    elif accuracy >= 60:
        print("⚠️  AI Classifier needs some improvements")
    else:
        print("🚨 AI Classifier needs significant improvements")
    
    return accuracy

def test_edge_cases():
    """Test edge cases and error handling"""
    
    classifier = GrievanceClassifier()
    
    print("\n🔍 Testing Edge Cases")
    print("=" * 40)
    
    edge_cases = [
        "",  # Empty string
        "   ",  # Whitespace only
        "a",  # Very short
        "This is a complaint without specific keywords",  # No matching keywords
        "URGENT EMERGENCY CRITICAL IMMEDIATE HELP NEEDED NOW!!!",  # All caps with urgency
    ]
    
    for i, case in enumerate(edge_cases, 1):
        result = classifier.classify_complaint(case)
        print(f"Edge Case {i}: '{case}'")
        print(f"Result: {result}")
        print("-" * 30)

def benchmark_performance():
    """Test classifier performance with multiple complaints"""
    
    import time
    
    classifier = GrievanceClassifier()
    
    # Sample complaints for performance testing
    complaints = [
        "Water supply issue in sector 5",
        "Road repair needed urgently",
        "Electricity problem in our area",
        "Garbage collection not happening",
        "Bus route timing issue",
        "Security concern in neighborhood"
    ] * 100  # 600 complaints total
    
    print("\n⚡ Performance Benchmark")
    print("=" * 30)
    
    start_time = time.time()
    
    for complaint in complaints:
        classifier.classify_complaint(complaint)
    
    end_time = time.time()
    total_time = end_time - start_time
    avg_time = total_time / len(complaints)
    
    print(f"Total Complaints: {len(complaints)}")
    print(f"Total Time: {total_time:.2f} seconds")
    print(f"Average Time per Complaint: {avg_time*1000:.2f} ms")
    print(f"Complaints per Second: {len(complaints)/total_time:.1f}")

if __name__ == "__main__":
    # Run all tests
    accuracy = test_classifier()
    test_edge_cases()
    benchmark_performance()
    
    print(f"\n🏁 All tests completed!")
    print(f"Overall AI Classifier Accuracy: {accuracy:.1f}%")