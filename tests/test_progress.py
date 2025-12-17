"""
Property-based tests for progress tracking system.
**Feature: telegram-file-converter-bot, Property 17: Progress tracking monotonicity**
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, Mock
from hypothesis import given, strategies as st, assume
from utils.progress_tracker import ProgressTracker
from utils.models import ConversionStatus, ProgressUpdate
from handlers.progress_handler import ProgressHandler

class TestProgressTrackingMonotonicity:
    """Test progress tracking monotonicity functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.progress_tracker = ProgressTracker()
    
    @given(
        job_id=st.text(min_size=5, max_size=50, alphabet=st.characters(blacklist_characters='\x00')),
        progress_values=st.lists(
            st.floats(min_value=0.0, max_value=100.0, allow_nan=False, allow_infinity=False),
            min_size=3,
            max_size=10
        )
    )
    @pytest.mark.asyncio
    async def test_progress_values_are_monotonic(self, job_id, progress_values):
        """
        Property: Progress values should be monotonic (never decrease) during processing.
        **Validates: Requirements 6.1, 6.2, 6.3**
        """
        assume(len(progress_values) >= 3)
        
        # Sort progress values to ensure they're increasing
        sorted_progress = sorted(progress_values)
        
        callback_calls = []
        
        async def mock_callback(progress_update: ProgressUpdate):
            callback_calls.append(progress_update.progress)
        
        # Start job
        await self.progress_tracker.start_job(job_id, mock_callback)
        
        # Update progress with sorted values
        for i, progress in enumerate(sorted_progress):
            message = f"Processing step {i+1}"
            await self.progress_tracker.update_progress(
                job_id, progress, message, ConversionStatus.PROCESSING
            )
        
        # Complete job
        await self.progress_tracker.complete_job(job_id, "Completed!")
        
        # Verify monotonicity
        assert len(callback_calls) >= 2  # At least start and one update
        
        # Check that progress never decreases
        for i in range(1, len(callback_calls)):
            current_progress = callback_calls[i]
            previous_progress = callback_calls[i-1]
            assert current_progress >= previous_progress, f"Progress decreased: {previous_progress} -> {current_progress}"
        
        # Final progress should be 100%
        assert callback_calls[-1] == 100.0
        
        # Clean up
        await self.progress_tracker.cleanup_job(job_id)
    
    @given(
        job_id=st.text(min_size=5, max_size=50, alphabet=st.characters(blacklist_characters='\x00')),
        decreasing_values=st.lists(
            st.floats(min_value=10.0, max_value=90.0, allow_nan=False, allow_infinity=False),
            min_size=3,
            max_size=5
        )
    )
    @pytest.mark.asyncio
    async def test_progress_prevents_backwards_movement(self, job_id, decreasing_values):
        """
        Property: Progress tracker should prevent backwards progress movement.
        **Validates: Requirements 6.2**
        """
        assume(len(decreasing_values) >= 3)
        
        # Reverse the values to make them decreasing
        decreasing_values = sorted(decreasing_values, reverse=True)
        
        callback_calls = []
        
        async def mock_callback(progress_update: ProgressUpdate):
            callback_calls.append(progress_update.progress)
        
        # Start job
        await self.progress_tracker.start_job(job_id, mock_callback)
        
        # Try to update with decreasing values
        for i, progress in enumerate(decreasing_values):
            message = f"Step {i+1}"
            await self.progress_tracker.update_progress(
                job_id, progress, message, ConversionStatus.PROCESSING
            )
        
        # Verify that progress never went backwards
        for i in range(1, len(callback_calls)):
            current_progress = callback_calls[i]
            previous_progress = callback_calls[i-1]
            assert current_progress >= previous_progress, f"Progress went backwards: {previous_progress} -> {current_progress}"
        
        # Clean up
        await self.progress_tracker.cleanup_job(job_id)
    
    @given(
        job_id=st.text(min_size=5, max_size=50, alphabet=st.characters(blacklist_characters='\x00')),
        out_of_range_values=st.lists(
            st.floats(min_value=-100.0, max_value=200.0, allow_nan=False, allow_infinity=False),
            min_size=2,
            max_size=5
        )
    )
    @pytest.mark.asyncio
    async def test_progress_values_are_clamped_to_valid_range(self, job_id, out_of_range_values):
        """
        Property: Progress values should be clamped to 0-100 range.
        **Validates: Requirements 6.2**
        """
        callback_calls = []
        
        async def mock_callback(progress_update: ProgressUpdate):
            callback_calls.append(progress_update.progress)
        
        # Start job
        await self.progress_tracker.start_job(job_id, mock_callback)
        
        # Update with out-of-range values
        for i, progress in enumerate(out_of_range_values):
            message = f"Step {i+1}"
            await self.progress_tracker.update_progress(
                job_id, progress, message, ConversionStatus.PROCESSING
            )
        
        # Verify all progress values are in valid range
        for progress in callback_calls:
            assert 0.0 <= progress <= 100.0, f"Progress out of range: {progress}"
        
        # Clean up
        await self.progress_tracker.cleanup_job(job_id)
    
    @pytest.mark.asyncio
    async def test_job_starts_at_zero_progress(self):
        """
        Property: All jobs should start at 0% progress.
        **Validates: Requirements 6.1**
        """
        job_id = "test_job_start"
        callback_calls = []
        
        async def mock_callback(progress_update: ProgressUpdate):
            callback_calls.append(progress_update)
        
        # Start job
        await self.progress_tracker.start_job(job_id, mock_callback)
        
        # First callback should be 0% progress
        assert len(callback_calls) >= 1
        assert callback_calls[0].progress == 0.0
        assert callback_calls[0].status == ConversionStatus.PENDING
        
        # Clean up
        await self.progress_tracker.cleanup_job(job_id)
    
    @pytest.mark.asyncio
    async def test_completed_jobs_reach_hundred_percent(self):
        """
        Property: Successfully completed jobs should reach 100% progress.
        **Validates: Requirements 6.3**
        """
        job_id = "test_job_complete"
        callback_calls = []
        
        async def mock_callback(progress_update: ProgressUpdate):
            callback_calls.append(progress_update)
        
        # Start and complete job
        await self.progress_tracker.start_job(job_id, mock_callback)
        await self.progress_tracker.update_progress(job_id, 50.0, "Halfway", ConversionStatus.PROCESSING)
        await self.progress_tracker.complete_job(job_id, "Done!")
        
        # Final callback should be 100% and completed
        final_update = callback_calls[-1]
        assert final_update.progress == 100.0
        assert final_update.status == ConversionStatus.COMPLETED
        
        # Clean up
        await self.progress_tracker.cleanup_job(job_id)
class TestConcurrentProcessingIsolation:
    """Test concurrent processing isolation functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.progress_tracker = ProgressTracker()
    
    @given(
        num_jobs=st.integers(min_value=2, max_value=5),
        job_prefix=st.text(min_size=3, max_size=10, alphabet=st.characters(blacklist_characters='\x00'))
    )
    @pytest.mark.asyncio
    async def test_concurrent_jobs_maintain_separate_progress(self, num_jobs, job_prefix):
        """
        Property: Multiple concurrent jobs should maintain separate progress tracking.
        **Validates: Requirements 8.2**
        """
        job_ids = [f"{job_prefix}_{i}" for i in range(num_jobs)]
        job_callbacks = {}
        
        # Create separate callback tracking for each job
        for job_id in job_ids:
            job_callbacks[job_id] = []
        
        async def create_callback(job_id):
            async def callback(progress_update: ProgressUpdate):
                job_callbacks[job_id].append(progress_update)
            return callback
        
        # Start all jobs concurrently
        start_tasks = []
        for job_id in job_ids:
            callback = await create_callback(job_id)
            task = self.progress_tracker.start_job(job_id, callback)
            start_tasks.append(task)
        
        await asyncio.gather(*start_tasks)
        
        # Update progress for each job with different values
        update_tasks = []
        for i, job_id in enumerate(job_ids):
            progress_value = (i + 1) * 20.0  # 20%, 40%, 60%, etc.
            task = self.progress_tracker.update_progress(
                job_id, progress_value, f"Job {i} progress", ConversionStatus.PROCESSING
            )
            update_tasks.append(task)
        
        await asyncio.gather(*update_tasks)
        
        # Verify each job has its own progress
        for i, job_id in enumerate(job_ids):
            expected_progress = (i + 1) * 20.0
            callbacks = job_callbacks[job_id]
            
            # Should have at least start and update callbacks
            assert len(callbacks) >= 2
            
            # Latest progress should match what we set
            latest_progress = callbacks[-1].progress
            assert latest_progress == expected_progress
            
            # Job ID should match
            for callback in callbacks:
                assert callback.job_id == job_id
        
        # Clean up all jobs
        cleanup_tasks = []
        for job_id in job_ids:
            task = self.progress_tracker.cleanup_job(job_id)
            cleanup_tasks.append(task)
        
        await asyncio.gather(*cleanup_tasks)
    
    @given(
        job_id_1=st.text(min_size=5, max_size=20, alphabet=st.characters(blacklist_characters='\x00')),
        job_id_2=st.text(min_size=5, max_size=20, alphabet=st.characters(blacklist_characters='\x00')),
        progress_1=st.floats(min_value=10.0, max_value=50.0, allow_nan=False, allow_infinity=False),
        progress_2=st.floats(min_value=60.0, max_value=90.0, allow_nan=False, allow_infinity=False)
    )
    @pytest.mark.asyncio
    async def test_job_progress_isolation(self, job_id_1, job_id_2, progress_1, progress_2):
        """
        Property: Progress updates for one job should not affect another job.
        **Validates: Requirements 8.2**
        """
        assume(job_id_1 != job_id_2)  # Ensure different job IDs
        
        callbacks_1 = []
        callbacks_2 = []
        
        async def callback_1(progress_update: ProgressUpdate):
            callbacks_1.append(progress_update)
        
        async def callback_2(progress_update: ProgressUpdate):
            callbacks_2.append(progress_update)
        
        # Start both jobs
        await self.progress_tracker.start_job(job_id_1, callback_1)
        await self.progress_tracker.start_job(job_id_2, callback_2)
        
        # Update job 1
        await self.progress_tracker.update_progress(
            job_id_1, progress_1, "Job 1 update", ConversionStatus.PROCESSING
        )
        
        # Update job 2
        await self.progress_tracker.update_progress(
            job_id_2, progress_2, "Job 2 update", ConversionStatus.PROCESSING
        )
        
        # Verify isolation
        # Job 1 callbacks should only contain job 1 updates
        for callback in callbacks_1:
            assert callback.job_id == job_id_1
        
        # Job 2 callbacks should only contain job 2 updates
        for callback in callbacks_2:
            assert callback.job_id == job_id_2
        
        # Latest progress should match what we set for each job
        assert callbacks_1[-1].progress == progress_1
        assert callbacks_2[-1].progress == progress_2
        
        # Clean up
        await self.progress_tracker.cleanup_job(job_id_1)
        await self.progress_tracker.cleanup_job(job_id_2)
    
    @pytest.mark.asyncio
    async def test_job_completion_isolation(self):
        """
        Property: Completing one job should not affect other active jobs.
        **Validates: Requirements 8.2**
        """
        job_id_1 = "job_complete_test_1"
        job_id_2 = "job_complete_test_2"
        
        callbacks_1 = []
        callbacks_2 = []
        
        async def callback_1(progress_update: ProgressUpdate):
            callbacks_1.append(progress_update)
        
        async def callback_2(progress_update: ProgressUpdate):
            callbacks_2.append(progress_update)
        
        # Start both jobs
        await self.progress_tracker.start_job(job_id_1, callback_1)
        await self.progress_tracker.start_job(job_id_2, callback_2)
        
        # Update both jobs
        await self.progress_tracker.update_progress(job_id_1, 50.0, "Job 1 halfway", ConversionStatus.PROCESSING)
        await self.progress_tracker.update_progress(job_id_2, 30.0, "Job 2 progress", ConversionStatus.PROCESSING)
        
        # Complete job 1
        await self.progress_tracker.complete_job(job_id_1, "Job 1 done")
        
        # Job 1 should be completed
        assert callbacks_1[-1].status == ConversionStatus.COMPLETED
        assert callbacks_1[-1].progress == 100.0
        
        # Job 2 should still be processing at 30%
        assert callbacks_2[-1].status == ConversionStatus.PROCESSING
        assert callbacks_2[-1].progress == 30.0
        
        # Update job 2 after job 1 completion
        await self.progress_tracker.update_progress(job_id_2, 80.0, "Job 2 almost done", ConversionStatus.PROCESSING)
        
        # Job 2 should now be at 80%
        assert callbacks_2[-1].progress == 80.0
        
        # Clean up
        await self.progress_tracker.cleanup_job(job_id_1)
        await self.progress_tracker.cleanup_job(job_id_2)
    
    @pytest.mark.asyncio
    async def test_concurrent_job_cleanup_isolation(self):
        """
        Property: Cleaning up one job should not affect other jobs.
        **Validates: Requirements 8.2**
        """
        job_ids = ["cleanup_test_1", "cleanup_test_2", "cleanup_test_3"]
        callbacks = {job_id: [] for job_id in job_ids}
        
        # Create callbacks
        async def create_callback(job_id):
            async def callback(progress_update: ProgressUpdate):
                callbacks[job_id].append(progress_update)
            return callback
        
        # Start all jobs
        for job_id in job_ids:
            callback = await create_callback(job_id)
            await self.progress_tracker.start_job(job_id, callback)
        
        # Update all jobs
        for i, job_id in enumerate(job_ids):
            await self.progress_tracker.update_progress(
                job_id, (i + 1) * 25.0, f"Update {i}", ConversionStatus.PROCESSING
            )
        
        # Get active jobs before cleanup
        active_jobs_before = await self.progress_tracker.get_active_jobs()
        assert len(active_jobs_before) == 3
        
        # Clean up middle job
        await self.progress_tracker.cleanup_job(job_ids[1])
        
        # Check remaining jobs are still active
        active_jobs_after = await self.progress_tracker.get_active_jobs()
        assert len(active_jobs_after) == 2
        assert job_ids[0] in active_jobs_after
        assert job_ids[2] in active_jobs_after
        assert job_ids[1] not in active_jobs_after
        
        # Update remaining jobs to ensure they still work
        await self.progress_tracker.update_progress(job_ids[0], 75.0, "Still working", ConversionStatus.PROCESSING)
        await self.progress_tracker.update_progress(job_ids[2], 85.0, "Also working", ConversionStatus.PROCESSING)
        
        # Verify updates worked
        assert callbacks[job_ids[0]][-1].progress == 75.0
        assert callbacks[job_ids[2]][-1].progress == 85.0
        
        # Clean up remaining jobs
        await self.progress_tracker.cleanup_job(job_ids[0])
        await self.progress_tracker.cleanup_job(job_ids[2])