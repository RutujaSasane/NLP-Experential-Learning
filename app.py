"""
AI-Powered Text Summarizer
Built with Streamlit and Hugging Face Transformers
"""

import streamlit as st
from transformers import pipeline
import torch
from utils.text_processing import (
    extract_text_from_pdf,
    extract_text_from_txt,
    clean_text,
    chunk_text,
    get_word_count,
    get_char_count,
    validate_text
)


# Page configuration
st.set_page_config(
    page_title="AI Text Summarizer",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stats-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .summary-box {
        background-color: #e8f5e9;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 5px solid #4CAF50;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_summarization_model(model_name: str):
    """
    Load and cache the summarization model with optimizations for CPU
    
    Args:
        model_name: Name of the Hugging Face model
        
    Returns:
        Summarization pipeline
    """
    device = 0 if torch.cuda.is_available() else -1
    
    # Optimize for CPU inference
    summarizer = pipeline(
        "summarization",
        model=model_name,
        device=device,
        torch_dtype=torch.float32,  # Use float32 for CPU
        model_kwargs={
            "low_cpu_mem_usage": True,
            "use_cache": True
        }
    )
    return summarizer


def summarize_text(text: str, summarizer, max_length: int, min_length: int, progress_callback=None) -> str:
    """
    Generate summary for the given text with optimizations
    
    Args:
        text: Input text to summarize
        summarizer: Loaded summarization pipeline
        max_length: Maximum length of summary
        min_length: Minimum length of summary
        progress_callback: Optional callback for progress updates
        
    Returns:
        str: Summarized text
    """
    # Check if text needs chunking (reduced threshold for faster processing)
    word_count = get_word_count(text)
    
    if word_count > 500:  # Lower threshold for better performance
        chunks = chunk_text(text, max_tokens=512)  # Smaller chunks
        summaries = []
        
        total_chunks = len(chunks)
        for idx, chunk in enumerate(chunks):
            if progress_callback:
                progress_callback(f"Processing chunk {idx + 1}/{total_chunks}...")
            
            summary = summarizer(
                chunk,
                max_length=max_length,
                min_length=min_length,
                do_sample=False,
                truncation=True,
                num_beams=2  # Reduce beam search for speed
            )
            summaries.append(summary[0]['summary_text'])
        
        # Combine chunk summaries
        combined_summary = ' '.join(summaries)
        
        # If combined summary is still too long, summarize it again
        if get_word_count(combined_summary) > max_length:
            if progress_callback:
                progress_callback("Refining final summary...")
            final_summary = summarizer(
                combined_summary,
                max_length=max_length,
                min_length=min_length,
                do_sample=False,
                truncation=True,
                num_beams=2
            )
            return final_summary[0]['summary_text']
        
        return combined_summary
    else:
        summary = summarizer(
            text,
            max_length=max_length,
            min_length=min_length,
            do_sample=False,
            truncation=True,
            num_beams=2  # Reduce beam search for speed
        )
        return summary[0]['summary_text']


def main():
    """Main application function"""
    
    # Header
    st.markdown('<p class="main-header">📝 AI Text Summarizer</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Transform long texts into concise summaries using AI</p>', unsafe_allow_html=True)
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Model selection (optimized for CPU performance)
        model_choice = st.selectbox(
            "Select Model",
            [
                "sshleifer/distilbart-cnn-12-6",  # Fast, lightweight
                "facebook/bart-large-cnn",  # Slower but higher quality
                "t5-small"  # Faster than t5-base
            ],
            help="DistilBART is recommended for CPU - 2x faster with 97% quality. BART-large is slower but higher quality."
        )
        
        # Summary length
        st.subheader("Summary Length")
        summary_length = st.select_slider(
            "Choose summary length",
            options=["Short", "Medium", "Long"],
            value="Medium"
        )
        
        # Map length to parameters
        length_params = {
            "Short": {"max_length": 80, "min_length": 30},
            "Medium": {"max_length": 150, "min_length": 50},
            "Long": {"max_length": 300, "min_length": 100}
        }
        
        max_len = length_params[summary_length]["max_length"]
        min_len = length_params[summary_length]["min_length"]
        
        st.info(f"**Max length:** {max_len} tokens\n\n**Min length:** {min_len} tokens")
        
        # Theme toggle
        st.subheader("🎨 Appearance")
        theme = st.radio("Theme", ["Light", "Dark"], index=0)
        
        # About section
        st.divider()
        st.subheader("ℹ️ About")
        st.markdown("""
        This app uses state-of-the-art AI models from Hugging Face to generate 
        accurate and coherent summaries of your text.
        
        **Features:**
        - PDF & TXT file support
        - Adjustable summary length
        - Word/character count
        - Download summaries
        
        **Performance Tips:**
        - DistilBART is 2x faster on CPU
        - Short texts (<500 words) take 30-60s
        - Long texts may take 2-3 minutes
        """)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📄 Input")
        
        # Input method selection
        input_method = st.radio(
            "Choose input method:",
            ["Type/Paste Text", "Upload File (PDF/TXT)"],
            horizontal=True
        )
        
        text_to_summarize = ""
        
        if input_method == "Type/Paste Text":
            text_to_summarize = st.text_area(
                "Enter your text here:",
                height=300,
                placeholder="Paste or type the text you want to summarize..."
            )
        else:
            uploaded_file = st.file_uploader(
                "Upload a file",
                type=["pdf", "txt"],
                help="Upload a PDF or TXT file to extract and summarize text"
            )
            
            if uploaded_file is not None:
                with st.spinner("Extracting text from file..."):
                    try:
                        if uploaded_file.type == "application/pdf":
                            text_to_summarize = extract_text_from_pdf(uploaded_file)
                        else:
                            text_to_summarize = extract_text_from_txt(uploaded_file)
                        
                        st.success("✅ Text extracted successfully!")
                        
                        # Show preview
                        with st.expander("📖 Preview Extracted Text"):
                            st.text_area("Extracted content:", text_to_summarize, height=200)
                    
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
        
        # Display input statistics
        if text_to_summarize:
            st.markdown("---")
            st.subheader("📊 Input Statistics")
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Words", get_word_count(text_to_summarize))
            with col_b:
                st.metric("Characters", get_char_count(text_to_summarize))
    
    with col2:
        st.header("✨ Summary")
        
        # Summarize button
        if st.button("🚀 Generate Summary", type="primary", use_container_width=True):
            # Validate text
            is_valid, error_msg = validate_text(text_to_summarize)
            
            if not is_valid:
                st.error(f"❌ {error_msg}")
            else:
                # Clean text
                cleaned_text = clean_text(text_to_summarize)
                
                # Load model and generate summary
                with st.spinner(f"Loading {model_choice} model..."):
                    try:
                        summarizer = load_summarization_model(model_choice)
                    except Exception as e:
                        st.error(f"❌ Error loading model: {str(e)}")
                        return
                
                # Progress container
                progress_placeholder = st.empty()
                
                try:
                    def update_progress(msg):
                        progress_placeholder.info(f"⏳ {msg}")
                    
                    update_progress("Generating summary... This may take 30-90 seconds.")
                    summary = summarize_text(cleaned_text, summarizer, max_len, min_len, update_progress)
                    
                    progress_placeholder.empty()
                    
                    # Store in session state
                    st.session_state.summary = summary
                    st.session_state.summary_generated = True
                    st.success("✅ Summary generated successfully!")
                    
                except Exception as e:
                    progress_placeholder.empty()
                    st.error(f"❌ Error generating summary: {str(e)}")
                    return
        
        # Display summary if generated
        if hasattr(st.session_state, 'summary_generated') and st.session_state.summary_generated:
            summary = st.session_state.summary
            
            st.markdown('<div class="summary-box">', unsafe_allow_html=True)
            st.markdown("### 📋 Generated Summary")
            st.write(summary)
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Summary statistics
            st.markdown("---")
            st.subheader("📊 Summary Statistics")
            col_c, col_d = st.columns(2)
            with col_c:
                st.metric("Words", get_word_count(summary))
            with col_d:
                st.metric("Characters", get_char_count(summary))
            
            # Compression ratio
            original_words = get_word_count(text_to_summarize)
            summary_words = get_word_count(summary)
            compression_ratio = (1 - summary_words / original_words) * 100
            st.metric("Compression", f"{compression_ratio:.1f}%")
            
            # Download button
            st.markdown("---")
            st.download_button(
                label="📥 Download Summary",
                data=summary,
                file_name="summary.txt",
                mime="text/plain",
                use_container_width=True
            )
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p>Built with ❤️ using Streamlit and Hugging Face Transformers</p>
        <p style='font-size: 0.8rem;'>Note: First-time model loading may take a few minutes. The model will be cached for faster subsequent use.</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
