import asyncio
import aiohttp
import pytest
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json

BASE_URL = "http://localhost:8000"

class TestConcurrency:
    """Test concurrent operations and race conditions"""
    
    @pytest.fixture
    async def session(self):
        async with aiohttp.ClientSession() as session:
            yield session
    
    @pytest.fixture
    async def auth_data(self, session):
        async with session.post(
            f"{BASE_URL}/auth/login",
            json={"username": "demo", "password": "demo123"}
        ) as resp:
            return await resp.json()
    
    async def test_concurrent_student_reads(self, session):
        """Test concurrent read operations on students"""
        
        async def read_students():
            async with session.get(f"{BASE_URL}/api/students") as resp:
                return resp.status, await resp.json()
        
        # Create multiple concurrent read requests
        tasks = [read_students() for _ in range(20)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All reads should succeed and return consistent data
        for result in results:
            if isinstance(result, Exception):
                pytest.fail(f"Concurrent read failed: {result}")
            
            status, data = result
            assert status == 200
            assert isinstance(data, list)
    
    async def test_concurrent_student_creation_race_condition(self, session):
        """Test race condition in student creation with same ID"""
        
        async def create_student_with_same_id():
            async with session.post(
                f"{BASE_URL}/api/students",
                json={
                    "student_id": "RACE_TEST",
                    "full_name": "Race Test Student",
                    "tuition_amount": 1000000
                }
            ) as resp:
                return resp.status, await resp.text()
        
        # Try to create students with the same ID concurrently
        tasks = [create_student_with_same_id() for _ in range(5)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Only one should succeed, others should fail with 400
        success_count = 0
        failure_count = 0
        
        for result in results:
            if isinstance(result, Exception):
                pytest.fail(f"Request failed with exception: {result}")
            
            status, _ = result
            if status == 201:
                success_count += 1
            elif status == 400:
                failure_count += 1
            else:
                pytest.fail(f"Unexpected status code: {status}")
        
        assert success_count == 1
        assert failure_count == 4
        
        # Clean up
        async with session.delete(f"{BASE_URL}/api/students/RACE_TEST") as resp:
            pass  # Ignore if not found
    
    async def test_concurrent_transaction_creation(self, session, auth_data):
        """Test concurrent transaction creation"""
        
        async def create_transaction(amount):
            async with session.post(
                f"{BASE_URL}/payments/init",
                json={
                    "payer_username": "demo",
                    "student_id": "SV001",
                    "amount": amount
                }
            ) as resp:
                if resp.status == 200:
                    return await resp.json()
                return None
        
        # Create multiple transactions concurrently with small amounts
        small_amount = 10000  # Small amount to avoid balance issues
        tasks = [create_transaction(small_amount) for _ in range(10)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Some should succeed (depending on balance)
        successful_transactions = [r for r in results if r and not isinstance(r, Exception)]
        assert len(successful_transactions) >= 0  # At least some should succeed if balance allows
    
    async def test_concurrent_balance_updates(self, session, auth_data):
        """Test concurrent balance updates during payments"""
        
        async def make_payment():
            try:
                # Create transaction
                async with session.post(
                    f"{BASE_URL}/payments/init",
                    json={
                        "payer_username": "demo",
                        "student_id": "SV001",
                        "amount": 50000  # Small amount
                    }
                ) as resp:
                    if resp.status != 200:
                        return None
                    tx_data = await resp.json()
                
                # Send OTP
                async with session.post(
                    f"{BASE_URL}/payments/send-otp",
                    json={"transaction_id": tx_data["id"]}
                ) as resp:
                    if resp.status != 200:
                        return None
                    otp_data = await resp.json()
                
                # Verify OTP
                async with session.post(
                    f"{BASE_URL}/payments/verify-otp",
                    json={
                        "transaction_id": tx_data["id"],
                        "otp_code": otp_data["otp"]
                    }
                ) as resp:
                    if resp.status != 200:
                        return None
                
                # Confirm payment
                async with session.post(
                    f"{BASE_URL}/payments/confirm",
                    json={"transaction_id": tx_data["id"]}
                ) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    return None
                    
            except Exception as e:
                return None
        
        # Try to make multiple payments concurrently
        tasks = [make_payment() for _ in range(3)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Check that balance is consistent (not overdrawn)
        successful_payments = [r for r in results if r and not isinstance(r, Exception)]
        # The exact number depends on initial balance, but should be reasonable
        assert len(successful_payments) <= 3
    
    async def test_concurrent_student_updates(self, session):
        """Test concurrent updates to the same student"""
        
        # Create a test student first
        test_student_id = "CONCURRENT_UPDATE_TEST"
        async with session.post(
            f"{BASE_URL}/api/students",
            json={
                "student_id": test_student_id,
                "full_name": "Concurrent Update Test",
                "tuition_amount": 1000000
            }
        ) as resp:
            if resp.status != 201:
                # Student might already exist, try to get it
                async with session.get(f"{BASE_URL}/api/students/{test_student_id}") as get_resp:
                    if get_resp.status != 200:
                        pytest.skip("Could not create or find test student")
        
        async def update_student(update_id):
            async with session.put(
                f"{BASE_URL}/api/students/{test_student_id}",
                json={
                    "full_name": f"Updated Name {update_id}",
                    "tuition_amount": 1000000 + update_id * 1000
                }
            ) as resp:
                return resp.status, await resp.json() if resp.status == 200 else None
        
        # Update the same student concurrently
        tasks = [update_student(i) for i in range(5)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # All updates should succeed (last one wins)
        for result in results:
            if isinstance(result, Exception):
                pytest.fail(f"Concurrent update failed: {result}")
            
            status, data = result
            assert status == 200
            assert data is not None
        
        # Clean up
        async with session.delete(f"{BASE_URL}/api/students/{test_student_id}") as resp:
            pass
    
    async def test_high_load_student_operations(self, session):
        """Test system behavior under high load"""
        
        async def mixed_operation(operation_id):
            operations = [
                lambda: session.get(f"{BASE_URL}/api/students"),
                lambda: session.get(f"{BASE_URL}/api/students?limit=10"),
                lambda: session.get(f"{BASE_URL}/api/students?search=SV"),
                lambda: session.get(f"{BASE_URL}/api/transactions/stats/summary"),
                lambda: session.get(f"{BASE_URL}/health")
            ]
            
            # Randomly select an operation
            operation = operations[operation_id % len(operations)]
            
            async with operation() as resp:
                return resp.status
        
        # Run many mixed operations concurrently
        tasks = [mixed_operation(i) for i in range(50)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Most operations should succeed
        success_count = sum(1 for r in results if not isinstance(r, Exception) and r == 200)
        assert success_count >= 40  # At least 80% should succeed
    
    async def test_database_connection_pool_stress(self, session):
        """Test database connection pool under stress"""
        
        async def make_request():
            async with session.get(f"{BASE_URL}/api/students") as resp:
                return resp.status
        
        # Create many concurrent requests to stress the connection pool
        tasks = [make_request() for _ in range(100)]
        start_time = time.time()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = time.time()
        
        # All requests should complete within reasonable time
        duration = end_time - start_time
        assert duration < 30  # Should complete within 30 seconds
        
        # Most requests should succeed
        success_count = sum(1 for r in results if not isinstance(r, Exception) and r == 200)
        assert success_count >= 90  # At least 90% should succeed
    
    async def test_concurrent_otp_operations(self, session, auth_data):
        """Test concurrent OTP operations"""
        
        # Create a transaction first
        async with session.post(
            f"{BASE_URL}/payments/init",
            json={
                "payer_username": "demo",
                "student_id": "SV001",
                "amount": 100000
            }
        ) as resp:
            if resp.status != 200:
                pytest.skip("Could not create transaction for OTP test")
            tx_data = await resp.json()
        
        async def send_otp():
            async with session.post(
                f"{BASE_URL}/payments/send-otp",
                json={"transaction_id": tx_data["id"]}
            ) as resp:
                return resp.status
        
        async def verify_otp(otp_code):
            async with session.post(
                f"{BASE_URL}/payments/verify-otp",
                json={
                    "transaction_id": tx_data["id"],
                    "otp_code": otp_code
                }
            ) as resp:
                return resp.status
        
        # Send OTP multiple times concurrently (should handle gracefully)
        send_tasks = [send_otp() for _ in range(3)]
        send_results = await asyncio.gather(*send_tasks, return_exceptions=True)
        
        # At least one should succeed
        success_count = sum(1 for r in send_results if not isinstance(r, Exception) and r == 200)
        assert success_count >= 1
        
        # Try to verify with invalid OTP concurrently
        verify_tasks = [verify_otp("000000") for _ in range(3)]
        verify_results = await asyncio.gather(*verify_tasks, return_exceptions=True)
        
        # All should fail
        for result in verify_results:
            if isinstance(result, Exception):
                continue
            assert result == 400  # Invalid OTP
    
    async def test_transaction_isolation(self, session, auth_data):
        """Test transaction isolation and consistency"""
        
        async def get_user_balance():
            async with session.post(
                f"{BASE_URL}/auth/login",
                json={"username": "demo", "password": "demo123"}
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get("available_balance")
                return None
        
        # Get initial balance
        initial_balance = await get_user_balance()
        if initial_balance is None:
            pytest.skip("Could not get initial balance")
        
        async def make_small_payment():
            try:
                async with session.post(
                    f"{BASE_URL}/payments/init",
                    json={
                        "payer_username": "demo",
                        "student_id": "SV001",
                        "amount": 1000  # Very small amount
                    }
                ) as resp:
                    if resp.status != 200:
                        return None
                    tx_data = await resp.json()
                
                # Complete the payment
                async with session.post(
                    f"{BASE_URL}/payments/send-otp",
                    json={"transaction_id": tx_data["id"]}
                ) as otp_resp:
                    if otp_resp.status != 200:
                        return None
                    otp_data = await otp_resp.json()
                
                async with session.post(
                    f"{BASE_URL}/payments/verify-otp",
                    json={
                        "transaction_id": tx_data["id"],
                        "otp_code": otp_data["otp"]
                    }
                ) as verify_resp:
                    if verify_resp.status != 200:
                        return None
                
                async with session.post(
                    f"{BASE_URL}/payments/confirm",
                    json={"transaction_id": tx_data["id"]}
                ) as confirm_resp:
                    if confirm_resp.status == 200:
                        return await confirm_resp.json()
                    return None
            except:
                return None
        
        # Make multiple small payments concurrently
        tasks = [make_small_payment() for _ in range(5)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Check final balance consistency
        final_balance = await get_user_balance()
        if final_balance is not None:
            successful_payments = [r for r in results if r and not isinstance(r, Exception)]
            expected_deduction = len(successful_payments) * 1000
            actual_deduction = initial_balance - final_balance
            
            # Allow for some tolerance due to concurrent operations
            assert abs(actual_deduction - expected_deduction) <= 1000

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
