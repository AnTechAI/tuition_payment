import pytest
import asyncio
import aiohttp
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"

class TestEdgeCases:
    """Test edge cases and boundary conditions"""
    
    @pytest.fixture
    async def session(self):
        async with aiohttp.ClientSession() as session:
            yield session
    
    @pytest.fixture
    async def auth_token(self, session):
        async with session.post(
            f"{BASE_URL}/auth/login",
            json={"username": "demo", "password": "demo123"}
        ) as resp:
            data = await resp.json()
            return data
    
    async def test_student_validation_edge_cases(self, session):
        """Test student creation with edge case inputs"""
        
        # Test negative tuition amount
        async with session.post(
            f"{BASE_URL}/api/students",
            json={
                "student_id": "EDGE001",
                "full_name": "Edge Case Student",
                "tuition_amount": -1000
            }
        ) as resp:
            assert resp.status == 422
        
        # Test zero tuition amount
        async with session.post(
            f"{BASE_URL}/api/students",
            json={
                "student_id": "EDGE002",
                "full_name": "Zero Amount Student",
                "tuition_amount": 0
            }
        ) as resp:
            assert resp.status == 422
        
        # Test very large tuition amount
        async with session.post(
            f"{BASE_URL}/api/students",
            json={
                "student_id": "EDGE003",
                "full_name": "Large Amount Student",
                "tuition_amount": 999999999999
            }
        ) as resp:
            assert resp.status == 201
        
        # Test duplicate student ID
        async with session.post(
            f"{BASE_URL}/api/students",
            json={
                "student_id": "SV001",
                "full_name": "Duplicate Student",
                "tuition_amount": 1000000
            }
        ) as resp:
            assert resp.status == 400
        
        # Test empty student ID
        async with session.post(
            f"{BASE_URL}/api/students",
            json={
                "student_id": "",
                "full_name": "Empty ID Student",
                "tuition_amount": 1000000
            }
        ) as resp:
            assert resp.status == 422
        
        # Test very long student name
        long_name = "A" * 1000
        async with session.post(
            f"{BASE_URL}/api/students",
            json={
                "student_id": "EDGE004",
                "full_name": long_name,
                "tuition_amount": 1000000
            }
        ) as resp:
            assert resp.status == 201
    
    async def test_transaction_edge_cases(self, session, auth_token):
        """Test transaction creation with edge cases"""
        
        # Test payment with insufficient balance
        async with session.post(
            f"{BASE_URL}/payments/init",
            json={
                "payer_username": "demo",
                "student_id": "SV001",
                "amount": 999999999999
            }
        ) as resp:
            assert resp.status == 400
        
        # Test payment with non-existent student
        async with session.post(
            f"{BASE_URL}/payments/init",
            json={
                "payer_username": "demo",
                "student_id": "NONEXISTENT",
                "amount": 1000000
            }
        ) as resp:
            assert resp.status == 404
        
        # Test payment with non-existent user
        async with session.post(
            f"{BASE_URL}/payments/init",
            json={
                "payer_username": "nonexistent",
                "student_id": "SV001",
                "amount": 1000000
            }
        ) as resp:
            assert resp.status == 404
    
    async def test_pagination_edge_cases(self, session):
        """Test pagination with edge cases"""
        
        # Test negative skip value
        async with session.get(f"{BASE_URL}/api/students?skip=-1") as resp:
            assert resp.status == 422
        
        # Test zero limit
        async with session.get(f"{BASE_URL}/api/students?limit=0") as resp:
            assert resp.status == 422
        
        # Test very large limit
        async with session.get(f"{BASE_URL}/api/students?limit=9999") as resp:
            assert resp.status == 422
        
        # Test large skip value
        async with session.get(f"{BASE_URL}/api/students?skip=999999") as resp:
            assert resp.status == 200
            data = await resp.json()
            assert len(data) == 0
    
    async def test_date_filtering_edge_cases(self, session):
        """Test date filtering with edge cases"""
        
        # Test invalid date format
        async with session.get(f"{BASE_URL}/api/transactions/1?start_date=invalid") as resp:
            assert resp.status == 422
        
        # Test future dates
        future_date = (datetime.now() + timedelta(days=365)).isoformat()
        async with session.get(f"{BASE_URL}/api/transactions/1?start_date={future_date}") as resp:
            assert resp.status == 200
            data = await resp.json()
            assert len(data) == 0
        
        # Test very old dates
        old_date = "1900-01-01T00:00:00Z"
        async with session.get(f"{BASE_URL}/api/transactions/1?start_date={old_date}") as resp:
            assert resp.status == 200
    
    async def test_otp_edge_cases(self, session, auth_token):
        """Test OTP functionality with edge cases"""
        
        # Create a transaction first
        async with session.post(
            f"{BASE_URL}/payments/init",
            json={
                "payer_username": "demo",
                "student_id": "SV001",
                "amount": 1000000
            }
        ) as resp:
            tx_data = await resp.json()
            transaction_id = tx_data["id"]
        
        # Test OTP verification with invalid transaction ID
        async with session.post(
            f"{BASE_URL}/payments/verify-otp",
            json={
                "transaction_id": 999999,
                "otp_code": "123456"
            }
        ) as resp:
            assert resp.status == 404
        
        # Test OTP verification with invalid code
        async with session.post(
            f"{BASE_URL}/payments/send-otp",
            json={"transaction_id": transaction_id}
        ) as resp:
            assert resp.status == 200
        
        async with session.post(
            f"{BASE_URL}/payments/verify-otp",
            json={
                "transaction_id": transaction_id,
                "otp_code": "invalid"
            }
        ) as resp:
            assert resp.status == 400
    
    async def test_concurrent_student_creation(self, session):
        """Test concurrent student creation to check for race conditions"""
        
        async def create_student(student_id):
            async with session.post(
                f"{BASE_URL}/api/students",
                json={
                    "student_id": f"CONCURRENT_{student_id}",
                    "full_name": f"Concurrent Student {student_id}",
                    "tuition_amount": 1000000
                }
            ) as resp:
                return resp.status, await resp.text()
        
        # Create multiple students concurrently
        tasks = [create_student(i) for i in range(10)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All should succeed
        for result in results:
            if isinstance(result, Exception):
                pytest.fail(f"Concurrent creation failed: {result}")
            status, _ = result
            assert status == 201
    
    async def test_concurrent_payment_processing(self, session, auth_token):
        """Test concurrent payment processing"""
        
        # Create multiple transactions concurrently
        async def create_transaction(i):
            async with session.post(
                f"{BASE_URL}/payments/init",
                json={
                    "payer_username": "demo",
                    "student_id": f"SV00{(i % 3) + 1}",  # Cycle through SV001, SV002, SV003
                    "amount": 100000  # Small amount to avoid balance issues
                }
            ) as resp:
                if resp.status == 200:
                    return await resp.json()
                return None
        
        tasks = [create_transaction(i) for i in range(5)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Check that at least some transactions were created successfully
        successful_transactions = [r for r in results if r and not isinstance(r, Exception)]
        assert len(successful_transactions) > 0
    
    async def test_memory_intensive_operations(self, session):
        """Test operations that might cause memory issues"""
        
        # Test retrieving large number of records
        async with session.get(f"{BASE_URL}/api/students?limit=1000") as resp:
            assert resp.status == 200
            data = await resp.json()
            # Should handle large datasets gracefully
            assert isinstance(data, list)
        
        # Test complex search queries
        async with session.get(f"{BASE_URL}/api/students?search=A") as resp:
            assert resp.status == 200
            data = await resp.json()
            assert isinstance(data, list)
    
    async def test_network_timeout_simulation(self, session):
        """Test behavior with slow network conditions"""
        
        # This would require mocking network delays in a real test environment
        # For now, we'll test that the API responds within reasonable time
        start_time = datetime.now()
        
        async with session.get(f"{BASE_URL}/api/students") as resp:
            end_time = datetime.now()
            response_time = (end_time - start_time).total_seconds()
            
            assert resp.status == 200
            assert response_time < 5.0  # Should respond within 5 seconds
    
    async def test_data_consistency_edge_cases(self, session):
        """Test data consistency in edge cases"""
        
        # Test updating student while transaction exists
        student_id = "SV001"
        
        # First, check if student exists and get initial state
        async with session.get(f"{BASE_URL}/api/students/{student_id}") as resp:
            if resp.status == 200:
                initial_data = await resp.json()
                
                # Try to update student
                async with session.put(
                    f"{BASE_URL}/api/students/{student_id}",
                    json={
                        "full_name": "Updated Name",
                        "is_paid": True
                    }
                ) as update_resp:
                    assert update_resp.status == 200
                
                # Verify update was applied
                async with session.get(f"{BASE_URL}/api/students/{student_id}") as resp:
                    updated_data = await resp.json()
                    assert updated_data["full_name"] == "Updated Name"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
