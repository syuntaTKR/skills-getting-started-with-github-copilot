"""
Tests for the Mergington High School Activities API
"""

import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)


def test_root_redirect():
    """Test that the root path redirects to index.html"""
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert "/static/index.html" in response.headers["location"]


def test_get_activities():
    """Test retrieving all activities"""
    response = client.get("/activities")
    assert response.status_code == 200
    
    data = response.json()
    assert "Chess Club" in data
    assert "Programming Class" in data
    assert "Gym Class" in data
    
    # Verify structure
    chess_club = data["Chess Club"]
    assert "description" in chess_club
    assert "schedule" in chess_club
    assert "max_participants" in chess_club
    assert "participants" in chess_club


def test_get_chess_club_details():
    """Test retrieving specific activity details"""
    response = client.get("/activities")
    data = response.json()
    
    chess_club = data["Chess Club"]
    assert chess_club["description"] == "Learn strategies and compete in chess tournaments"
    assert chess_club["schedule"] == "Fridays, 3:30 PM - 5:00 PM"
    assert chess_club["max_participants"] == 12


def test_signup_for_activity():
    """Test signing up for an activity"""
    response = client.post("/activities/Chess Club/signup?email=test@mergington.edu")
    assert response.status_code == 200
    
    data = response.json()
    assert "message" in data
    assert "test@mergington.edu" in data["message"]
    assert "Chess Club" in data["message"]
    
    # Verify the student was added
    activities = client.get("/activities").json()
    assert "test@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_for_nonexistent_activity():
    """Test signing up for an activity that doesn't exist"""
    response = client.post("/activities/Nonexistent Club/signup?email=test@mergington.edu")
    assert response.status_code == 404
    assert "Activity not found" in response.text


def test_activities_have_participants():
    """Test that activities have the expected initial participants"""
    response = client.get("/activities")
    data = response.json()
    
    # Verify initial participants
    assert len(data["Chess Club"]["participants"]) >= 2
    assert "michael@mergington.edu" in data["Chess Club"]["participants"]
    assert "daniel@mergington.edu" in data["Chess Club"]["participants"]


def test_gym_class_has_max_participants():
    """Test that Gym Class has the highest max participants"""
    response = client.get("/activities")
    data = response.json()
    
    max_participants = data["Gym Class"]["max_participants"]
    assert max_participants == 30
