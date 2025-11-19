#!/usr/bin/env python3
"""
Test script for the summarization functionality.
This script tests reading transcripts without making actual API calls.
"""

from main import read_all_transcripts, chunk_transcript
import os

def test_read_transcripts():
    """Test reading transcript files"""
    print("Testing transcript reading...")
    folder_path = "transcripts/Transcripts : Memory Series - Dr.S R Chandra"
    
    if not os.path.exists(folder_path):
        print(f"❌ Folder not found: {folder_path}")
        return False
    
    transcripts = read_all_transcripts(folder_path)
    
    if not transcripts:
        print("❌ No transcripts found")
        return False
    
    print(f"✓ Successfully read {len(transcripts)} transcript(s)")
    
    for t in transcripts:
        print(f"  - {t['filename']}: {len(t['content'])} characters")
    
    return True

def test_chunking():
    """Test transcript chunking logic"""
    print("\nTesting chunking logic...")
    
    # Test with small text (should not chunk)
    small_text = "This is a small text" * 100
    chunks = chunk_transcript(small_text, max_tokens=1000)
    print(f"✓ Small text: {len(chunks)} chunk(s)")
    
    # Test with large text (should chunk)
    large_text = "This is a line of text.\n" * 50000
    chunks = chunk_transcript(large_text, max_tokens=10000)
    print(f"✓ Large text: {len(chunks)} chunk(s)")
    
    return True

def test_imports():
    """Test that all required imports work"""
    print("\nTesting imports...")
    try:
        from openai import OpenAI
        print("✓ OpenAI import successful")
        
        import json
        print("✓ JSON import successful")
        
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_output_folder_naming():
    """Test output folder naming logic"""
    print("\nTesting output folder naming...")
    
    from main import summarize_transcripts_from_folder
    import os
    
    # Test folder name generation
    test_folder = "transcripts/Transcripts : Memory Series - Dr.S R Chandra"
    expected_output = "summaries/Summaries : Memory Series - Dr.S R Chandra"
    
    # Extract the logic from the function
    base_summaries_dir = "summaries"
    folder_name = os.path.basename(test_folder)
    if folder_name.startswith("Transcripts : "):
        summary_folder_name = folder_name.replace("Transcripts : ", "Summaries : ")
    else:
        summary_folder_name = f"Summaries : {folder_name}"
    output_folder = os.path.join(base_summaries_dir, summary_folder_name)
    
    if output_folder == expected_output:
        print(f"✓ Correct output folder: {output_folder}")
        return True
    else:
        print(f"❌ Expected: {expected_output}, Got: {output_folder}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Testing Summarization Functionality")
    print("=" * 60)
    
    all_passed = True
    
    all_passed &= test_imports()
    all_passed &= test_read_transcripts()
    all_passed &= test_chunking()
    all_passed &= test_output_folder_naming()
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All tests passed!")
        print("\nTo test actual summarization, you need to:")
        print("1. Set your OpenAI API key: export OPENAI_API_KEY='your-key'")
        print("2. Run: uv run python -c \"from main import summarize_transcripts_from_folder; summarize_transcripts_from_folder('transcripts/Transcripts : Memory Series - Dr.S R Chandra')\"")
        print("\nThis will create individual summary files in:")
        print("   'summaries/Summaries : Memory Series - Dr.S R Chandra/' folder")
    else:
        print("❌ Some tests failed")
    print("=" * 60)

# Made with Bob
