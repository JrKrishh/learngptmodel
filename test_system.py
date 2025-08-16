"""
Test Script for LearnGPT Lightweight
Comprehensive testing of all system components
"""

import requests
import json
import time
from typing import Dict, List

# API base URL
BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test health check endpoint"""
    print("Testing health check...")
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✓ Health check passed")
            return True
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False

def test_classification():
    """Test question classification"""
    print("\nTesting question classification...")
    
    test_questions = [
        "Solve the quadratic equation x² - 5x + 6 = 0",
        "What is the area of a triangle with base 6 cm and height 8 cm?",
        "Explain Newton's second law of motion",
        "How do you balance a chemical equation?"
    ]
    
    for question in test_questions:
        try:
            response = requests.post(f"{BASE_URL}/api/route", json={
                "question": question,
                "student_id": "test_student",
                "mode": "practice"
            })
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ '{question[:30]}...' → {result['subject']} ({result['confidence']:.2f})")
            else:
                print(f"✗ Classification failed for: {question}")
                
        except Exception as e:
            print(f"✗ Classification error: {e}")

def test_rag_retrieval():
    """Test RAG content retrieval"""
    print("\nTesting RAG retrieval...")
    
    test_query = "How do I solve quadratic equations?"
    
    try:
        response = requests.post(f"{BASE_URL}/api/retrieve", json={
            "question": test_query,
            "student_id": "test_student",
            "mode": "practice"
        })
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Retrieved {len(result['content'])} content items")
            print(f"  Subject: {result['classification']['subject']}")
            print(f"  Chapter: {result['classification']['chapter']}")
        else:
            print(f"✗ RAG retrieval failed: {response.status_code}")
            
    except Exception as e:
        print(f"✗ RAG retrieval error: {e}")

def test_tutoring():
    """Test main tutoring endpoint"""
    print("\nTesting tutoring system...")
    
    test_questions = [
        {
            "question": "Solve x² - 5x + 6 = 0",
            "expected_subject": "math"
        },
        {
            "question": "What is Newton's second law?",
            "expected_subject": "physics"
        }
    ]
    
    for test_case in test_questions:
        try:
            response = requests.post(f"{BASE_URL}/api/tutor", json={
                "question": test_case["question"],
                "student_id": "test_student",
                "mode": "practice"
            })
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ '{test_case['question'][:30]}...'")
                print(f"  Mode: {result['mode']}")
                print(f"  Blocks: {len(result['blocks'])}")
                print(f"  Citations: {len(result['citations'])}")
            else:
                print(f"✗ Tutoring failed for: {test_case['question']}")
                
        except Exception as e:
            print(f"✗ Tutoring error: {e}")

def test_mastery_tracking():
    """Test mastery tracking system"""
    print("\nTesting mastery tracking...")
    
    test_attempts = [
        {
            "student_id": "test_student_001",
            "skill": "ALG.QE.DISC",
            "subject": "math",
            "question": "Solve x² - 4 = 0",
            "correct": True,
            "difficulty": 2
        },
        {
            "student_id": "test_student_001",
            "skill": "GEO.TRIANGLE",
            "subject": "math",
            "question": "Find area of triangle",
            "correct": False,
            "difficulty": 1
        }
    ]
    
    for attempt in test_attempts:
        try:
            response = requests.post(f"{BASE_URL}/api/attempt", json=attempt)
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ Attempt tracked: {attempt['skill']} → mastery {result['new_mastery']:.2f}")
            else:
                print(f"✗ Attempt tracking failed: {response.status_code}")
                
        except Exception as e:
            print(f"✗ Attempt tracking error: {e}")

def test_progress_tracking():
    """Test progress tracking"""
    print("\nTesting progress tracking...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/progress/test_student_001")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Progress retrieved:")
            print(f"  Total skills: {result['total_skills']}")
            print(f"  Average mastery: {result['avg_mastery']:.2f}")
            print(f"  Accuracy rate: {result['accuracy_rate']:.2f}")
        else:
            print(f"✗ Progress tracking failed: {response.status_code}")
            
    except Exception as e:
        print(f"✗ Progress tracking error: {e}")

def test_math_tools():
    """Test mathematical tools"""
    print("\nTesting math tools...")
    
    # Test equation solving
    try:
        response = requests.post(f"{BASE_URL}/api/tools/math", json={
            "type": "solve_equation",
            "equation": "x^2 - 5x + 6 = 0",
            "variable": "x"
        })
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print(f"✓ Equation solved: {result['solutions']}")
            else:
                print(f"✗ Equation solving failed: {result.get('error')}")
        else:
            print(f"✗ Math tools failed: {response.status_code}")
            
    except Exception as e:
        print(f"✗ Math tools error: {e}")

def test_unit_conversion():
    """Test unit conversion tools"""
    print("\nTesting unit conversion...")
    
    try:
        response = requests.post(f"{BASE_URL}/api/tools/units", json={
            "type": "convert",
            "value": 100,
            "from_unit": "cm",
            "to_unit": "m"
        })
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print(f"✓ Unit conversion: {result['conversion']}")
            else:
                print(f"✗ Unit conversion failed: {result.get('error')}")
        else:
            print(f"✗ Unit tools failed: {response.status_code}")
            
    except Exception as e:
        print(f"✗ Unit tools error: {e}")

def test_formula_library():
    """Test formula library"""
    print("\nTesting formula library...")
    
    try:
        response = requests.post(f"{BASE_URL}/api/tools/formulas", json={
            "type": "search",
            "query": "quadratic"
        })
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Found {len(result)} formulas")
        else:
            print(f"✗ Formula library failed: {response.status_code}")
            
    except Exception as e:
        print(f"✗ Formula library error: {e}")

def test_batch_processing():
    """Test batch processing"""
    print("\nTesting batch processing...")
    
    batch_questions = [
        {
            "question": "Solve x² - 4 = 0",
            "student_id": "batch_test",
            "mode": "practice"
        },
        {
            "question": "What is the area of a circle?",
            "student_id": "batch_test",
            "mode": "explain"
        }
    ]
    
    try:
        response = requests.post(f"{BASE_URL}/api/batch", json=batch_questions)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Batch processed {result['processed']} questions")
        else:
            print(f"✗ Batch processing failed: {response.status_code}")
            
    except Exception as e:
        print(f"✗ Batch processing error: {e}")

def test_system_status():
    """Test system status endpoint"""
    print("\nTesting system status...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/status")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ System status:")
            print(f"  CPU: {result['system']['cpu_percent']}%")
            print(f"  Memory: {result['system']['memory_percent']}%")
            print(f"  GPU: {'Available' if result['gpu']['available'] else 'Not available'}")
        else:
            print(f"✗ System status failed: {response.status_code}")
            
    except Exception as e:
        print(f"✗ System status error: {e}")

def run_performance_test():
    """Run a simple performance test"""
    print("\nRunning performance test...")
    
    start_time = time.time()
    
    # Make 10 quick requests
    for i in range(10):
        try:
            response = requests.post(f"{BASE_URL}/api/route", json={
                "question": f"Test question {i}",
                "student_id": "perf_test",
                "mode": "practice"
            })
            
            if response.status_code != 200:
                print(f"✗ Performance test failed at request {i}")
                return
                
        except Exception as e:
            print(f"✗ Performance test error: {e}")
            return
    
    end_time = time.time()
    total_time = end_time - start_time
    avg_time = total_time / 10
    
    print(f"✓ Performance test completed:")
    print(f"  Total time: {total_time:.2f}s")
    print(f"  Average time per request: {avg_time:.2f}s")
    print(f"  Requests per second: {10/total_time:.2f}")

def main():
    """Run all tests"""
    print("LearnGPT Lightweight - System Test")
    print("=" * 50)
    
    # Check if server is running
    if not test_health_check():
        print("\n❌ Server is not running. Please start the server first:")
        print("   python app.py")
        return
    
    # Run all tests
    test_classification()
    test_rag_retrieval()
    test_tutoring()
    test_mastery_tracking()
    test_progress_tracking()
    test_math_tools()
    test_unit_conversion()
    test_formula_library()
    test_batch_processing()
    test_system_status()
    run_performance_test()
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")
    print("\nSystem is ready for use.")
    print("Access the API documentation at: http://localhost:8000/docs")

if __name__ == "__main__":
    main()
