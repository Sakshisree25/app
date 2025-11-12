import requests
import sys
import json
from datetime import datetime

class HealthChatbotAPITester:
    def __init__(self, base_url="https://healthassist-10.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_data = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
        
        result = {
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {name}")
        if details:
            print(f"    Details: {details}")

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
        
        if headers:
            test_headers.update(headers)

        try:
            # Use longer timeout for chat endpoints due to GPT-5 response time
            timeout = 45 if 'chat' in endpoint else 15
            
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=timeout)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=timeout)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}"
            
            if not success:
                details += f" (Expected: {expected_status})"
                try:
                    error_data = response.json()
                    details += f", Response: {error_data}"
                except:
                    details += f", Response: {response.text[:200]}"
            
            self.log_test(name, success, details)
            
            if success:
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                return False, {}

        except Exception as e:
            self.log_test(name, False, f"Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_signup(self):
        """Test user signup"""
        timestamp = datetime.now().strftime('%H%M%S')
        signup_data = {
            "email": f"test_user_{timestamp}@example.com",
            "password": "TestPass123!",
            "name": f"Test User {timestamp}"
        }
        
        success, response = self.run_test("User Signup", "POST", "auth/signup", 200, signup_data)
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_data = response.get('user', {})
            self.log_test("Token Storage After Signup", True, f"Token received and stored")
            return True
        else:
            self.log_test("Token Storage After Signup", False, "No token received")
            return False

    def test_login(self):
        """Test user login with existing user"""
        if not self.user_data:
            self.log_test("Login Test", False, "No user data available for login test")
            return False
            
        login_data = {
            "email": self.user_data.get('email'),
            "password": "TestPass123!"
        }
        
        success, response = self.run_test("User Login", "POST", "auth/login", 200, login_data)
        
        if success and 'access_token' in response:
            self.token = response['access_token']  # Update token
            self.log_test("Token Update After Login", True, "New token received")
            return True
        else:
            self.log_test("Token Update After Login", False, "No token received")
            return False

    def test_chat_general(self):
        """Test chat with general health category"""
        if not self.token:
            self.log_test("Chat General Health", False, "No authentication token")
            return False
            
        chat_data = {
            "message": "I have a mild fever and headache. What should I do?",
            "disease_category": "general"
        }
        
        success, response = self.run_test("Chat - General Health", "POST", "chat", 200, chat_data)
        
        if success and 'response' in response:
            self.log_test("GPT-5 Response Generation", True, f"Response length: {len(response['response'])} chars")
            return True
        else:
            self.log_test("GPT-5 Response Generation", False, "No response generated")
            return False

    def test_chat_mental(self):
        """Test chat with mental health category"""
        if not self.token:
            self.log_test("Chat Mental Health", False, "No authentication token")
            return False
            
        chat_data = {
            "message": "I've been feeling anxious and stressed lately.",
            "disease_category": "mental"
        }
        
        return self.run_test("Chat - Mental Health", "POST", "chat", 200, chat_data)

    def test_chat_high_alert(self):
        """Test chat with high alert category"""
        if not self.token:
            self.log_test("Chat High Alert", False, "No authentication token")
            return False
            
        chat_data = {
            "message": "I'm experiencing chest pain and shortness of breath.",
            "disease_category": "high_alert"
        }
        
        return self.run_test("Chat - High Alert", "POST", "chat", 200, chat_data)

    def test_emergency_helplines(self):
        """Test emergency helplines endpoint"""
        success, response = self.run_test("Emergency Helplines", "GET", "emergency-helplines", 200)
        
        if success and isinstance(response, list):
            categories = set()
            indian_numbers = 0
            
            for helpline in response:
                categories.add(helpline.get('category'))
                number = helpline.get('number', '')
                # Check for Indian emergency numbers
                if any(num in number for num in ['104', '102', '112', '108', '1066']):
                    indian_numbers += 1
            
            expected_categories = {'general', 'mental', 'high_alert'}
            categories_match = categories == expected_categories
            
            self.log_test("Helpline Categories", categories_match, 
                         f"Found: {categories}, Expected: {expected_categories}")
            self.log_test("Indian Emergency Numbers", indian_numbers > 0, 
                         f"Found {indian_numbers} Indian emergency numbers")
            
            return success and categories_match
        
        return False

    def test_unauthorized_access(self):
        """Test unauthorized access to protected endpoints"""
        # Temporarily remove token
        original_token = self.token
        self.token = None
        
        success, _ = self.run_test("Unauthorized Chat Access", "POST", "chat", 403, 
                                 {"message": "test", "disease_category": "general"})
        
        # Restore token
        self.token = original_token
        return success

    def test_invalid_category(self):
        """Test chat with invalid category"""
        if not self.token:
            self.log_test("Invalid Category Test", False, "No authentication token")
            return False
            
        chat_data = {
            "message": "Test message",
            "disease_category": "invalid_category"
        }
        
        # This should still work as backend uses default for invalid categories
        return self.run_test("Chat - Invalid Category", "POST", "chat", 200, chat_data)

    def run_all_tests(self):
        """Run comprehensive API test suite"""
        print("🚀 Starting Health Chatbot API Tests")
        print("=" * 50)
        
        # Basic connectivity
        self.test_root_endpoint()
        
        # Authentication flow
        self.test_signup()
        self.test_login()
        
        # Chat functionality
        self.test_chat_general()
        self.test_chat_mental()
        self.test_chat_high_alert()
        
        # Emergency helplines
        self.test_emergency_helplines()
        
        # Security tests
        self.test_unauthorized_access()
        
        # Edge cases
        self.test_invalid_category()
        
        # Print summary
        print("\n" + "=" * 50)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        print(f"Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Save detailed results
        with open('/app/backend_test_results.json', 'w') as f:
            json.dump({
                'summary': {
                    'total_tests': self.tests_run,
                    'passed_tests': self.tests_passed,
                    'success_rate': (self.tests_passed/self.tests_run)*100
                },
                'test_results': self.test_results
            }, f, indent=2)
        
        return self.tests_passed == self.tests_run

def main():
    tester = HealthChatbotAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())