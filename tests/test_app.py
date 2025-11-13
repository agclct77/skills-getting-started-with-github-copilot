import pytest
from fastapi.testclient import TestClient
from src.app import app, activities

client = TestClient(app)


@pytest.fixture
def reset_activities():
    """Reset activities to original state before each test"""
    original_activities = {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
        "Gym Class": {
            "description": "Physical education and sports activities",
            "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
            "max_participants": 30,
            "participants": ["john@mergington.edu", "olivia@mergington.edu"]
        },
        "Basketball Team": {
            "description": "Competitive basketball team with regular games and tournaments",
            "schedule": "Mondays and Thursdays, 4:00 PM - 6:00 PM",
            "max_participants": 15,
            "participants": ["alex@mergington.edu", "jordan@mergington.edu"]
        },
        "Soccer Club": {
            "description": "Soccer training and inter-school matches",
            "schedule": "Tuesdays and Fridays, 3:45 PM - 5:15 PM",
            "max_participants": 25,
            "participants": ["sam@mergington.edu", "taylor@mergington.edu"]
        },
        "Art Studio": {
            "description": "Painting, drawing, and mixed media art projects",
            "schedule": "Wednesdays, 3:30 PM - 5:30 PM",
            "max_participants": 16,
            "participants": ["lily@mergington.edu", "maya@mergington.edu"]
        },
        "Drama Club": {
            "description": "Theater performances, acting workshops, and stage productions",
            "schedule": "Tuesdays and Thursdays, 4:00 PM - 6:00 PM",
            "max_participants": 20,
            "participants": ["ethan@mergington.edu", "grace@mergington.edu"]
        },
        "Debate Team": {
            "description": "Competitive debates and public speaking training",
            "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 14,
            "participants": ["noah@mergington.edu", "ava@mergington.edu"]
        },
        "Math Olympiad": {
            "description": "Advanced mathematics problem solving and competitions",
            "schedule": "Saturdays, 10:00 AM - 12:00 PM",
            "max_participants": 10,
            "participants": ["lucas@mergington.edu", "zoe@mergington.edu"]
        }
    }
    
    # Clear and restore original activities
    activities.clear()
    activities.update(original_activities)
    yield
    # Cleanup after test if needed


class TestRoutes:
    """Test FastAPI routes"""
    
    def test_root_redirect(self):
        """Test root endpoint redirects to static HTML"""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307  # Redirect status
        assert response.headers["location"] == "/static/index.html"
    
    def test_get_activities(self, reset_activities):
        """Test getting all activities"""
        response = client.get("/activities")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, dict)
        assert "Chess Club" in data
        assert "Programming Class" in data
        assert len(data) == 9  # Should have 9 activities
        
        # Check structure of an activity
        chess_club = data["Chess Club"]
        assert "description" in chess_club
        assert "schedule" in chess_club
        assert "max_participants" in chess_club
        assert "participants" in chess_club
        assert isinstance(chess_club["participants"], list)


class TestSignup:
    """Test activity signup functionality"""
    
    def test_signup_success(self, reset_activities):
        """Test successful signup for an activity"""
        response = client.post(
            "/activities/Chess Club/signup?email=newstudent@mergington.edu"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "newstudent@mergington.edu" in data["message"]
        assert "Chess Club" in data["message"]
        
        # Verify participant was added
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert "newstudent@mergington.edu" in activities_data["Chess Club"]["participants"]
    
    def test_signup_duplicate(self, reset_activities):
        """Test signup with duplicate email"""
        # First signup
        client.post("/activities/Chess Club/signup?email=test@mergington.edu")
        
        # Second signup with same email should fail
        response = client.post(
            "/activities/Chess Club/signup?email=test@mergington.edu"
        )
        assert response.status_code == 400
        
        data = response.json()
        assert "already signed up" in data["detail"].lower()
    
    def test_signup_nonexistent_activity(self, reset_activities):
        """Test signup for non-existent activity"""
        response = client.post(
            "/activities/Nonexistent Activity/signup?email=test@mergington.edu"
        )
        assert response.status_code == 404
        
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_signup_activity_full(self, reset_activities):
        """Test signup when activity is at capacity"""
        # Fill up Math Olympiad (max 10 participants, currently has 2)
        for i in range(8):
            response = client.post(f"/activities/Math Olympiad/signup?email=student{i}@mergington.edu")
            assert response.status_code == 200
        
        # Verify it's now full (10 participants)
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert len(activities_data["Math Olympiad"]["participants"]) == 10
        
        # Try to add one more - this should fail
        response = client.post(
            "/activities/Math Olympiad/signup?email=overflow@mergington.edu"
        )
        assert response.status_code == 400
        
        data = response.json()
        assert "full capacity" in data["detail"].lower()


class TestRemoveParticipant:
    """Test participant removal functionality"""
    
    def test_remove_participant_success(self, reset_activities):
        """Test successful participant removal"""
        # Remove an existing participant
        response = client.delete(
            "/activities/Chess Club/participants/michael@mergington.edu"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "michael@mergington.edu" in data["message"]
        assert "Chess Club" in data["message"]
        
        # Verify participant was removed
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert "michael@mergington.edu" not in activities_data["Chess Club"]["participants"]
    
    def test_remove_nonexistent_participant(self, reset_activities):
        """Test removing non-existent participant"""
        response = client.delete(
            "/activities/Chess Club/participants/nonexistent@mergington.edu"
        )
        assert response.status_code == 404
        
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_remove_from_nonexistent_activity(self, reset_activities):
        """Test removing participant from non-existent activity"""
        response = client.delete(
            "/activities/Nonexistent Activity/participants/test@mergington.edu"
        )
        assert response.status_code == 404
        
        data = response.json()
        assert "not found" in data["detail"].lower()


class TestIntegration:
    """Integration tests combining multiple operations"""
    
    def test_signup_and_remove_flow(self, reset_activities):
        """Test complete flow of signing up and then removing a participant"""
        email = "testflow@mergington.edu"
        activity = "Programming Class"
        
        # 1. Sign up
        signup_response = client.post(f"/activities/{activity}/signup?email={email}")
        assert signup_response.status_code == 200
        
        # 2. Verify signup
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert email in activities_data[activity]["participants"]
        
        # 3. Remove participant
        remove_response = client.delete(f"/activities/{activity}/participants/{email}")
        assert remove_response.status_code == 200
        
        # 4. Verify removal
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert email not in activities_data[activity]["participants"]
    
    def test_activity_capacity_tracking(self, reset_activities):
        """Test that activity capacity is properly tracked"""
        activity = "Math Olympiad"  # Has 2 participants, max 10
        
        # Get initial state
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        initial_count = len(activities_data[activity]["participants"])
        max_participants = activities_data[activity]["max_participants"]
        
        # Add participants up to capacity
        spots_available = max_participants - initial_count
        for i in range(spots_available):
            response = client.post(f"/activities/{activity}/signup?email=capacity{i}@mergington.edu")
            assert response.status_code == 200
        
        # Verify activity is now at capacity
        activities_response = client.get("/activities")
        activities_data = activities_response.json()
        assert len(activities_data[activity]["participants"]) == max_participants