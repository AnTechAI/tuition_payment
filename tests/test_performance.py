import asyncio
import aiohttp
import pytest
import time
from datetime import datetime
import statistics

BASE_URL = "http://localhost:8000"

class TestPerformance:
    """Test API performance and response times"""
    
    @pytest.fixture
    async def session(self):
        async with aiohttp.ClientSession() as session:
            yield session
    
    async def test_response_times(self, session):
        """Test response times for various endpoints"""
        
        endpoints = [
            "/health",
            "/api/students",
            "/api/students?limit=10",
            "/api/students?search=SV",
            "/api/transactions/stats/summary"
        ]
        
        response_times = {}
        
        for endpoint in endpoints:
            times = []
            for _ in range(10):  # Test each endpoint 10 times
                start_time = time.time()
                async with session.get(f"{BASE_URL}{endpoint}") as resp:
                    await resp.json()
                end_time = time.time()
                times.append(end_time - start_time)
            
            avg_time = statistics.mean(times)
            max_time = max(times)
            min_time = min(times)
            
            response_times[endpoint] = {
                "average": avg_time,
                "max": max_time,
                "min": min_time,
                "times": times
            }
            
            # Assert reasonable response times
            assert avg_time < 2.0, f"Average response time for {endpoint} too slow: {avg_time}s"
            assert max_time < 5.0, f"Max response time for {endpoint} too slow: {max_time}s"
        
        return response_times
    
    async def test_pagination_performance(self, session):
        """Test performance with different pagination sizes"""
        
        page_sizes = [10, 50, 100, 500]
        performance_data = {}
        
        for page_size in page_sizes:
            times = []
            for _ in range(5):
                start_time = time.time()
                async with session.get(f"{BASE_URL}/api/students?limit={page_size}") as resp:
                    data = await resp.json()
                end_time = time.time()
                times.append(end_time - start_time)
            
            avg_time = statistics.mean(times)
            performance_data[page_size] = {
                "average_time": avg_time,
                "record_count": len(data)
            }
            
            # Response time should be reasonable even for larger page sizes
            assert avg_time < 3.0, f"Pagination performance degraded with page size {page_size}: {avg_time}s"
        
        return performance_data
    
    async def test_concurrent_request_performance(self, session):
        """Test performance under concurrent load"""
        
        async def make_request(request_id):
            start_time = time.time()
            async with session.get(f"{BASE_URL}/api/students") as resp:
                data = await resp.json()
            end_time = time.time()
            return {
                "request_id": request_id,
                "response_time": end_time - start_time,
                "status": resp.status,
                "data_size": len(data)
            }
        
        # Test with increasing concurrent request counts
        concurrent_counts = [5, 10, 20, 50]
        performance_results = {}
        
        for concurrent_count in concurrent_counts:
            start_time = time.time()
            tasks = [make_request(i) for i in range(concurrent_count)]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            total_time = time.time() - start_time
            
            # Filter out exceptions
            valid_results = [r for r in results if not isinstance(r, Exception)]
            response_times = [r["response_time"] for r in valid_results]
            
            performance_results[concurrent_count] = {
                "total_time": total_time,
                "successful_requests": len(valid_results),
                "average_response_time": statistics.mean(response_times) if response_times else 0,
                "max_response_time": max(response_times) if response_times else 0,
                "min_response_time": min(response_times) if response_times else 0
            }
            
            # All requests should succeed
            assert len(valid_results) == concurrent_count
            # Total time should be reasonable
            assert total_time < 10.0, f"Total time for {concurrent_count} concurrent requests too slow: {total_time}s"
        
        return performance_results
    
    async def test_database_query_performance(self, session):
        """Test performance of different database queries"""
        
        query_tests = [
            {
                "name": "simple_list",
                "url": "/api/students",
                "expected_max_time": 1.0
            },
            {
                "name": "filtered_list",
                "url": "/api/students?is_paid=false",
                "expected_max_time": 1.0
            },
            {
                "name": "search_query",
                "url": "/api/students?search=SV",
                "expected_max_time": 1.5
            },
            {
                "name": "complex_filter",
                "url": "/api/students?search=SV&is_paid=false&limit=50",
                "expected_max_time": 2.0
            },
            {
                "name": "transaction_stats",
                "url": "/api/transactions/stats/summary",
                "expected_max_time": 2.0
            }
        ]
        
        query_performance = {}
        
        for test in query_tests:
            times = []
            for _ in range(5):
                start_time = time.time()
                async with session.get(f"{BASE_URL}{test['url']}") as resp:
                    await resp.json()
                end_time = time.time()
                times.append(end_time - start_time)
            
            avg_time = statistics.mean(times)
            max_time = max(times)
            
            query_performance[test["name"]] = {
                "average_time": avg_time,
                "max_time": max_time,
                "times": times
            }
            
            assert max_time < test["expected_max_time"], f"Query {test['name']} too slow: {max_time}s"
        
        return query_performance
    
    async def test_memory_usage_stress(self, session):
        """Test memory usage with large data operations"""
        
        # Test retrieving large datasets
        large_operations = [
            "/api/students?limit=1000",
            "/api/students?search=A",  # Should return many results
            "/api/transactions/all?limit=500"
        ]
        
        memory_test_results = {}
        
        for operation in large_operations:
            start_time = time.time()
            async with session.get(f"{BASE_URL}{operation}") as resp:
                data = await resp.json()
            end_time = time.time()
            
            response_time = end_time - start_time
            data_size = len(data)
            
            memory_test_results[operation] = {
                "response_time": response_time,
                "data_size": data_size,
                "avg_time_per_record": response_time / data_size if data_size > 0 else 0
            }
            
            # Should handle large datasets gracefully
            assert response_time < 5.0, f"Large dataset operation too slow: {response_time}s"
            assert isinstance(data, list), "Response should be a list"
        
        return memory_test_results
    
    async def test_api_throughput(self, session):
        """Test API throughput under sustained load"""
        
        async def sustained_request():
            start_time = time.time()
            async with session.get(f"{BASE_URL}/api/students") as resp:
                await resp.json()
            end_time = time.time()
            return end_time - start_time
        
        # Run sustained load for 30 seconds
        duration = 30
        start_time = time.time()
        request_count = 0
        response_times = []
        
        while time.time() - start_time < duration:
            # Run 5 concurrent requests
            tasks = [sustained_request() for _ in range(5)]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Collect response times
            for result in results:
                if not isinstance(result, Exception):
                    response_times.append(result)
                    request_count += 1
        
        total_time = time.time() - start_time
        throughput = request_count / total_time  # requests per second
        
        throughput_data = {
            "total_requests": request_count,
            "total_time": total_time,
            "throughput_rps": throughput,
            "average_response_time": statistics.mean(response_times) if response_times else 0,
            "max_response_time": max(response_times) if response_times else 0
        }
        
        # Assert reasonable throughput
        assert throughput > 10, f"Throughput too low: {throughput} requests/second"
        assert statistics.mean(response_times) < 2.0, f"Average response time too high during sustained load"
        
        return throughput_data
    
    async def test_error_handling_performance(self, session):
        """Test that error responses are also fast"""
        
        error_endpoints = [
            "/api/students/NONEXISTENT",
            "/api/transactions/999999",
            "/api/students?limit=99999",  # Invalid limit
            "/api/students?skip=-1"  # Invalid skip
        ]
        
        error_performance = {}
        
        for endpoint in error_endpoints:
            times = []
            for _ in range(5):
                start_time = time.time()
                async with session.get(f"{BASE_URL}{endpoint}") as resp:
                    await resp.text()  # Don't parse JSON for error responses
                end_time = time.time()
                times.append(end_time - start_time)
            
            avg_time = statistics.mean(times)
            error_performance[endpoint] = {
                "average_time": avg_time,
                "times": times
            }
            
            # Error responses should also be fast
            assert avg_time < 1.0, f"Error response too slow for {endpoint}: {avg_time}s"
        
        return error_performance

if __name__ == "__main__":
    pytest.main([__file__, "-v"])