"""
Demo script to show progress tracking working.
"""

import asyncio
from utils.progress_tracker import progress_tracker
from utils.models import ConversionStatus

async def demo_progress_tracking():
    """Demonstrate progress tracking functionality."""
    print("📊 Progress Tracking Demo")
    print("=" * 40)
    
    job_id = "demo_conversion_job"
    progress_updates = []
    
    async def progress_callback(progress_update):
        """Callback to capture progress updates."""
        progress_updates.append(progress_update)
        status_emoji = {
            ConversionStatus.PENDING: "⏳",
            ConversionStatus.PROCESSING: "🔄", 
            ConversionStatus.COMPLETED: "✅",
            ConversionStatus.FAILED: "❌"
        }
        emoji = status_emoji.get(progress_update.status, "🔄")
        print(f"{emoji} {progress_update.progress:5.1f}% - {progress_update.message}")
    
    try:
        # Start job
        print("\\n🚀 Starting conversion job...")
        await progress_tracker.start_job(job_id, progress_callback)
        
        # Simulate conversion progress
        conversion_steps = [
            (10.0, "Analyzing file..."),
            (25.0, "Preparing conversion..."),
            (40.0, "Converting video stream..."),
            (65.0, "Converting audio stream..."),
            (80.0, "Optimizing output..."),
            (95.0, "Finalizing..."),
        ]
        
        for progress, message in conversion_steps:
            await asyncio.sleep(0.5)  # Simulate processing time
            await progress_tracker.update_progress(
                job_id, progress, message, ConversionStatus.PROCESSING
            )
        
        # Complete job
        await asyncio.sleep(0.5)
        await progress_tracker.complete_job(job_id, "Conversion completed successfully!")
        
        print("\\n" + "=" * 40)
        print("✅ Progress tracking demo completed!")
        
        # Verify monotonicity
        print("\\n🔍 Verifying progress monotonicity:")
        for i in range(1, len(progress_updates)):
            current = progress_updates[i].progress
            previous = progress_updates[i-1].progress
            if current >= previous:
                print(f"   ✅ {previous:5.1f}% → {current:5.1f}% (monotonic)")
            else:
                print(f"   ❌ {previous:5.1f}% → {current:5.1f}% (ERROR: went backwards!)")
        
        print(f"\\n📈 Total progress updates: {len(progress_updates)}")
        print(f"🎯 Final progress: {progress_updates[-1].progress}%")
        print(f"🏁 Final status: {progress_updates[-1].status.value}")
        
    finally:
        # Cleanup
        await progress_tracker.cleanup_job(job_id)
        print("\\n🧹 Cleaned up job tracking")

async def demo_concurrent_jobs():
    """Demonstrate concurrent job tracking."""
    print("\\n" + "=" * 40)
    print("🔄 Concurrent Jobs Demo")
    print("=" * 40)
    
    job_callbacks = {}
    
    async def create_callback(job_name):
        job_callbacks[job_name] = []
        async def callback(progress_update):
            job_callbacks[job_name].append(progress_update)
            print(f"[{job_name}] {progress_update.progress:5.1f}% - {progress_update.message}")
        return callback
    
    # Start multiple jobs
    jobs = ["Video_Job", "Audio_Job", "Image_Job"]
    
    print("\\n🚀 Starting multiple concurrent jobs...")
    for job in jobs:
        callback = await create_callback(job)
        await progress_tracker.start_job(job, callback)
    
    # Update jobs with different progress
    print("\\n📊 Updating jobs concurrently...")
    for i in range(3):
        for j, job in enumerate(jobs):
            progress = (i + 1) * 25 + j * 5  # Different progress for each job
            message = f"Step {i+1} processing"
            await progress_tracker.update_progress(
                job, progress, message, ConversionStatus.PROCESSING
            )
        await asyncio.sleep(0.3)
    
    # Complete all jobs
    print("\\n🏁 Completing all jobs...")
    for job in jobs:
        await progress_tracker.complete_job(job, f"{job} completed!")
    
    # Verify isolation
    print("\\n🔍 Verifying job isolation:")
    for job in jobs:
        updates = job_callbacks[job]
        print(f"   {job}: {len(updates)} updates, final: {updates[-1].progress}%")
    
    # Cleanup
    for job in jobs:
        await progress_tracker.cleanup_job(job)
    
    print("\\n✅ Concurrent jobs demo completed!")

async def main():
    """Run all demos."""
    await demo_progress_tracking()
    await demo_concurrent_jobs()

if __name__ == "__main__":
    asyncio.run(main())