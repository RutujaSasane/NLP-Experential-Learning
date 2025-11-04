"""
Quick test script to verify summarization performance
Run this to test if the optimizations are working
"""

import time
from transformers import pipeline
import torch

print("=" * 60)
print("Text Summarizer Performance Test")
print("=" * 60)

# Test text
test_text = """
Artificial intelligence (AI) has become one of the most transformative 
technologies of the 21st century. From self-driving cars to virtual assistants, 
AI is reshaping how we live and work. Machine learning, a subset of AI, enables 
computers to learn from data without explicit programming. Deep learning, another 
important area, uses neural networks to process complex patterns. As AI continues 
to advance, it raises important questions about ethics, privacy, and the future 
of work. Companies worldwide are investing billions in AI research and development. 
The technology has applications in healthcare, finance, education, and many other 
sectors. However, challenges remain in making AI systems more transparent, fair, 
and accountable.
"""

print(f"\nTest text length: {len(test_text.split())} words")
print("\nTesting DistilBART (optimized model)...")
print("-" * 60)

try:
    start = time.time()
    
    # Load model with optimizations
    summarizer = pipeline(
        "summarization",
        model="sshleifer/distilbart-cnn-12-6",
        device=-1,  # CPU
        torch_dtype=torch.float32,
        model_kwargs={"low_cpu_mem_usage": True, "use_cache": True}
    )
    
    load_time = time.time() - start
    print(f"✅ Model loaded in {load_time:.2f} seconds")
    
    # Generate summary
    print("\nGenerating summary...")
    start = time.time()
    
    summary = summarizer(
        test_text,
        max_length=80,
        min_length=30,
        do_sample=False,
        truncation=True,
        num_beams=2  # Optimized beam search
    )
    
    summary_time = time.time() - start
    print(f"✅ Summary generated in {summary_time:.2f} seconds")
    
    print("\n" + "=" * 60)
    print("SUMMARY:")
    print("-" * 60)
    print(summary[0]['summary_text'])
    print("-" * 60)
    
    print(f"\n📊 Performance Results:")
    print(f"   Total time: {load_time + summary_time:.2f} seconds")
    print(f"   Model loading: {load_time:.2f}s")
    print(f"   Summarization: {summary_time:.2f}s")
    
    if summary_time < 90:
        print("\n✅ PASSED: Performance is optimized!")
        print("   Expected: < 90 seconds for short text")
        print(f"   Actual: {summary_time:.2f} seconds")
    else:
        print("\n⚠️  WARNING: Slower than expected")
        print("   This might be due to:")
        print("   - First-time model download")
        print("   - Limited CPU resources")
        print("   - Other applications using CPU/RAM")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure dependencies are installed: pip install -r requirements.txt")
    print("2. Check internet connection (for first-time model download)")
    print("3. Ensure at least 4GB RAM is available")

print("\n" + "=" * 60)
print("Test complete!")
print("=" * 60)
