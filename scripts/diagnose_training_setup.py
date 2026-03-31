#!/usr/bin/env python3
"""
Diagnostic script to check training setup before starting.
Verifies data files, tokenizer, GPU, and other prerequisites.
"""

import os
import sys
import time
import json
from pathlib import Path

def print_section(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def check_data_files():
    """Check if parquet files exist and are readable."""
    print_section("📁 DATA FILES CHECK")
    
    try:
        from nanochat.common import get_base_dir
        from nanochat.dataset import list_parquet_files
        import pyarrow.parquet as pq
        
        base_dir = get_base_dir()
        data_dir = os.path.join(base_dir, "base_data")
        
        print(f"Data directory: {data_dir}")
        print(f"Exists: {os.path.exists(data_dir)}")
        
        if not os.path.exists(data_dir):
            print("❌ Data directory does not exist!")
            return False
        
        parquet_files = list_parquet_files()
        print(f"\nFound {len(parquet_files)} parquet file(s)")
        
        if len(parquet_files) == 0:
            print("❌ No parquet files found!")
            print(f"   Expected location: {data_dir}")
            print("   You may need to download data or add book shards.")
            return False
        
        # Check first few files
        print("\nChecking first 3 files:")
        for i, filepath in enumerate(parquet_files[:3]):
            filename = os.path.basename(filepath)
            file_size = os.path.getsize(filepath) / (1024*1024)  # MB
            print(f"  {i+1}. {filename} ({file_size:.1f} MB)", end=" ... ")
            
            try:
                pf = pq.ParquetFile(filepath)
                num_groups = pf.num_row_groups
                print(f"✅ ({num_groups} row groups)")
            except Exception as e:
                print(f"❌ ERROR: {e}")
                return False
        
        # Check train/val split
        train_files = parquet_files[:-1] if len(parquet_files) > 1 else parquet_files
        val_files = parquet_files[-1:] if len(parquet_files) > 1 else []
        
        print(f"\nSplit:")
        print(f"  Train: {len(train_files)} file(s)")
        print(f"  Val: {len(val_files)} file(s)")
        
        if len(train_files) == 0:
            print("❌ No training files available!")
            return False
        
        print("\n✅ Data files check passed!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("   Make sure you're in the virtual environment and dependencies are installed.")
        return False
    except Exception as e:
        print(f"❌ Error checking data files: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_tokenizer():
    """Check if tokenizer is available and working."""
    print_section("🔤 TOKENIZER CHECK")
    
    try:
        from nanochat.tokenizer import get_tokenizer
        
        print("Loading tokenizer...")
        start = time.time()
        tokenizer = get_tokenizer()
        load_time = time.time() - start
        
        vocab_size = tokenizer.get_vocab_size()
        bos_token = tokenizer.get_bos_token_id()
        
        print(f"✅ Tokenizer loaded in {load_time:.2f}s")
        print(f"   Vocab size: {vocab_size:,}")
        print(f"   BOS token ID: {bos_token}")
        
        # Test encoding
        test_text = "Hello, world! This is a test."
        print(f"\nTesting encoding: '{test_text}'")
        encoded = tokenizer.encode(test_text)
        print(f"   Encoded: {len(encoded)} tokens")
        print(f"   First 10 tokens: {encoded[:10]}")
        
        # Test batch encoding
        test_batch = ["First document.", "Second document.", "Third document."]
        print(f"\nTesting batch encoding ({len(test_batch)} documents)...")
        start = time.time()
        batch_encoded = tokenizer.encode(test_batch, num_threads=4)
        batch_time = time.time() - start
        total_tokens = sum(len(t) for t in batch_encoded)
        print(f"   ✅ Encoded in {batch_time:.3f}s")
        print(f"   Total tokens: {total_tokens}")
        print(f"   Rate: {total_tokens/batch_time:.0f} tokens/sec")
        
        print("\n✅ Tokenizer check passed!")
        return True
        
    except Exception as e:
        print(f"❌ Tokenizer check failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_gpu():
    """Check GPU availability and memory."""
    print_section("🎮 GPU CHECK")
    
    try:
        import torch
        
        if not torch.cuda.is_available():
            print("⚠️  CUDA not available - will use CPU (very slow!)")
            return True  # Not a failure, just a warning
        
        device_count = torch.cuda.device_count()
        print(f"CUDA available: ✅")
        print(f"Device count: {device_count}")
        
        for i in range(device_count):
            props = torch.cuda.get_device_properties(i)
            total_memory = props.total_memory / (1024**3)  # GB
            print(f"\nDevice {i}: {props.name}")
            print(f"  Total memory: {total_memory:.2f} GB")
            print(f"  Compute capability: {props.major}.{props.minor}")
            
            # Check current memory usage
            torch.cuda.set_device(i)
            allocated = torch.cuda.memory_allocated(i) / (1024**3)
            reserved = torch.cuda.memory_reserved(i) / (1024**3)
            print(f"  Allocated: {allocated:.2f} GB")
            print(f"  Reserved: {reserved:.2f} GB")
            print(f"  Free: {total_memory - reserved:.2f} GB")
        
        print("\n✅ GPU check passed!")
        return True
        
    except Exception as e:
        print(f"❌ GPU check failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_training_state():
    """Check if there's an existing training state file."""
    print_section("📊 TRAINING STATE CHECK")
    
    state_file = os.environ.get('NANOCHAT_TRAINING_STATE_FILE', '/tmp/nanochat_training_state.json')
    
    if os.path.exists(state_file):
        print(f"Found existing state file: {state_file}")
        try:
            with open(state_file, 'r') as f:
                state = json.load(f)
            
            if state.get('active', False):
                print("⚠️  Training appears to be active!")
                print(f"   Step: {state.get('step', 'unknown')}")
                print(f"   Status: {state.get('status', 'unknown')}")
                print(f"   Last update: {time.ctime(state.get('last_update', 0))}")
                print("\n   You may want to check if training is actually running:")
                print("   ps aux | grep base_train")
            else:
                print("✅ Training is not active (safe to start new run)")
        except Exception as e:
            print(f"⚠️  Could not read state file: {e}")
    else:
        print("✅ No existing state file (clean start)")
    
    return True

def main():
    print("\n" + "="*70)
    print("  🩺 TRAINING SETUP DIAGNOSTIC")
    print("="*70)
    
    checks = [
        ("Data Files", check_data_files),
        ("Tokenizer", check_tokenizer),
        ("GPU", check_gpu),
        ("Training State", check_training_state),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n❌ {name} check crashed: {e}")
            results[name] = False
    
    # Summary
    print_section("📋 SUMMARY")
    
    all_passed = all(results.values())
    
    for name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {name:20s} {status}")
    
    if all_passed:
        print("\n✅ All checks passed! Ready to start training.")
        return 0
    else:
        print("\n❌ Some checks failed. Please fix issues before training.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

