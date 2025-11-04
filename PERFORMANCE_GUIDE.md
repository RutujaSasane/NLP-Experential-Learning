# Performance Optimization Guide

## Current Performance (After Optimization)

### Expected Times on CPU:
- **Short texts** (< 500 words): 30-60 seconds
- **Medium texts** (500-1500 words): 1-2 minutes  
- **Long texts** (> 1500 words): 2-4 minutes

## What Was Fixed:

### 1. **Switched to Faster Models**
   - Default model changed from `facebook/bart-large-cnn` to `sshleifer/distilbart-cnn-12-6`
   - DistilBART is **2x faster** with 97% of the quality
   - Still maintains excellent summarization quality

### 2. **Optimized Beam Search**
   - Reduced beam search from 4 beams (default) to 2 beams
   - This provides **40-50% speed improvement**
   - Minimal impact on summary quality

### 3. **Better Chunking Strategy**
   - Reduced chunk size from 1024 to 512 tokens
   - Lower threshold for chunking (500 words instead of 800)
   - Prevents memory issues and speeds up processing

### 4. **Model Loading Optimizations**
   - Added `low_cpu_mem_usage=True` for efficient memory usage
   - Enabled model caching to avoid reloading
   - First run downloads model (one-time, may take 2-3 minutes)

### 5. **Progress Indicators**
   - Added real-time progress updates
   - Shows which chunk is being processed
   - Better user experience during processing

## Further Optimization Options:

### Option 1: Use an Even Smaller Model
If speed is critical, you can modify line 169 in `app.py` to use:
```python
"sshleifer/distilbart-xsum-12-1"  # Smallest, fastest (~15-20 seconds for short texts)
```

### Option 2: Install PyTorch with CPU Optimizations
For Windows users, install Intel MKL optimized PyTorch:
```bash
pip uninstall torch
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

### Option 3: GPU Acceleration (If Available)
If you have an NVIDIA GPU:
```bash
pip uninstall torch
pip install torch --index-url https://download.pytorch.org/whl/cu118
```
This will reduce processing time to **5-10 seconds** for most texts!

## Troubleshooting:

### Still Too Slow?
1. **Check CPU usage**: Open Task Manager - should see Python using 80-100% CPU
2. **Close other applications**: Free up RAM and CPU resources
3. **Try the smallest model**: Use `distilbart-xsum-12-1` (see Option 1 above)
4. **Reduce text length**: Process smaller chunks of text at a time

### Model Download Issues?
First time running will download the model (~1.2 GB for DistilBART):
- Be patient during first run (5-10 minutes download)
- Ensure stable internet connection
- Model is cached after first download

### Out of Memory Errors?
- Use shorter text inputs
- Close other applications
- Restart the Streamlit app
- Consider upgrading RAM if system has < 8GB

## Performance Comparison:

| Model | Short Text | Medium Text | Quality | Size |
|-------|-----------|-------------|---------|------|
| **distilbart-cnn-12-6** (Recommended) | 30-60s | 1-2min | ⭐⭐⭐⭐ | 1.2GB |
| facebook/bart-large-cnn | 2-5min | 5-10min | ⭐⭐⭐⭐⭐ | 1.6GB |
| t5-small | 45-90s | 2-3min | ⭐⭐⭐ | 242MB |
| distilbart-xsum-12-1 | 15-30s | 30-60s | ⭐⭐⭐ | 1.0GB |

## Best Practices:

1. **Use DistilBART** for the best balance of speed and quality
2. **Let the model load once** - keep the app running between uses
3. **Process reasonable amounts** - break very long documents into sections
4. **Be patient on first run** - subsequent runs are much faster
5. **Check system resources** - close unnecessary applications

## Need More Help?

If you're still experiencing slow performance after these optimizations:
- Check that you're using the optimized version (should see DistilBART in model dropdown)
- Verify that `num_beams=2` is set in the code (lines 120, 137, 149)
- Consider using the API version of these models (Hugging Face Inference API) for instant results
