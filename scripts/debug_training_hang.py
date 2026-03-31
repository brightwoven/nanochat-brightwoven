#!/usr/bin/env python3
"""
Debug script to diagnose training hang issues.
Tests each component individually to isolate the problem.
"""

import os
import sys
import time
import traceback
from pathlib import Path

def test_imports():
    """Test if all imports work."""
    print("="*70)
    print("TEST 1: Imports")
    print("="*70)
    try:
        import torch
        import pyarrow.parquet as pq
        from nanochat.dataset import list_parquet_files
        from nanochat.tokenizer import get_tokenizer
        from nanochat.common import get_base_dir
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        traceback.print_exc()
        return False

def test_data_files():
    """Test if data files are accessible."""
    print("\n" + "="*70)
    print("TEST 2: Data Files")
    print("="*70)
    try:
        from nanochat.dataset import list_parquet_files
        
        parquet_files = list_parquet_files()
        print(f"Found {len(parquet_files)} parquet files")
        
        if len(parquet_files) == 0:
            print("❌ No parquet files found!")
            return False
        
        # Test reading first file
        print(f"\nTesting first file: {os.path.basename(parquet_files[0])}")
        import pyarrow.parquet as pq
        pf = pq.ParquetFile(parquet_files[0])
        print(f"  Row groups: {pf.num_row_groups}")
        
        # Test reading first row group
        print("  Reading first row group...")
        t0 = time.time()
        rg = pf.read_row_group(0)
        batch = rg.column('text').to_pylist()
        dt = time.time() - t0
        print(f"  ✅ Read {len(batch)} documents in {dt:.3f}s")
        
        if len(batch) == 0:
            print("  ⚠️  Warning: Empty batch")
        
        return True
    except Exception as e:
        print(f"❌ Data file test failed: {e}")
        traceback.print_exc()
        return False

def test_tokenizer():
    """Test tokenizer loading and encoding."""
    print("\n" + "="*70)
    print("TEST 3: Tokenizer")
    print("="*70)
    try:
        from nanochat.tokenizer import get_tokenizer
        
        print("Loading tokenizer...")
        t0 = time.time()
        tokenizer = get_tokenizer()
        dt = time.time() - t0
        print(f"✅ Tokenizer loaded in {dt:.3f}s")
        
        # Test encoding
        test_text = "Hello, world! This is a test."
        print(f"\nTesting encoding: '{test_text}'")
        t0 = time.time()
        encoded = tokenizer.encode(test_text)
        dt = time.time() - t0
        print(f"  ✅ Encoded in {dt:.3f}s → {len(encoded)} tokens")
        
        # Test batch encoding
        test_batch = ["First document.", "Second document."]
        print(f"\nTesting batch encoding ({len(test_batch)} documents)...")
        t0 = time.time()
        batch_encoded = tokenizer.encode(test_batch, num_threads=4)
        dt = time.time() - t0
        total_tokens = sum(len(t) for t in batch_encoded)
        print(f"  ✅ Encoded in {dt:.3f}s → {total_tokens} tokens")
        
        return True
    except Exception as e:
        print(f"❌ Tokenizer test failed: {e}")
        traceback.print_exc()
        return False

def test_data_loader_minimal():
    """Test minimal data loader operation."""
    print("\n" + "="*70)
    print("TEST 4: Data Loader (Minimal)")
    print("="*70)
    try:
        from nanochat.dataloader import tokenizing_distributed_data_loader_with_state
        
        print("Creating data loader...")
        print("  Config: B=2, T=128 (minimal)")
        
        loader = tokenizing_distributed_data_loader_with_state(
            B=2,
            T=128,
            split="train",
            device="cpu",  # Use CPU to avoid GPU issues
            tokenizer_threads=2,
            tokenizer_batch_size=32
        )
        
        print("  ✅ Data loader created")
        print("\nFetching first batch (this may take a moment)...")
        print("  Starting at:", time.strftime("%H:%M:%S"))
        
        t0 = time.time()
        timeout = 60  # 60 second timeout
        start_time = time.time()
        
        try:
            x, y, state = next(loader)
            dt = time.time() - t0
            print(f"\n  ✅ First batch loaded in {dt:.2f}s")
            print(f"  Shape: {x.shape}")
            print(f"  State: {state}")
            return True
        except TimeoutError:
            print(f"\n  ❌ Timeout after {timeout} seconds")
            print("  Data loader is hanging!")
            return False
        except Exception as e:
            print(f"\n  ❌ Error loading batch: {e}")
            traceback.print_exc()
            return False
            
    except Exception as e:
        print(f"❌ Data loader test failed: {e}")
        traceback.print_exc()
        return False

def test_gpu():
    """Test GPU availability."""
    print("\n" + "="*70)
    print("TEST 5: GPU")
    print("="*70)
    try:
        import torch
        
        if not torch.cuda.is_available():
            print("⚠️  CUDA not available - will use CPU")
            return True
        
        print(f"✅ CUDA available")
        print(f"  Device count: {torch.cuda.device_count()}")
        
        for i in range(torch.cuda.device_count()):
            props = torch.cuda.get_device_properties(i)
            print(f"  Device {i}: {props.name}")
            print(f"    Memory: {props.total_memory / (1024**3):.2f} GB")
        
        return True
    except Exception as e:
        print(f"❌ GPU test failed: {e}")
        return False

def main():
    print("\n" + "="*70)
    print("  🔍 TRAINING HANG DIAGNOSTIC")
    print("="*70)
    print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    tests = [
        ("Imports", test_imports),
        ("Data Files", test_data_files),
        ("Tokenizer", test_tokenizer),
        ("Data Loader", test_data_loader_minimal),
        ("GPU", test_gpu),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except KeyboardInterrupt:
            print(f"\n\n⚠️  Test interrupted by user")
            print(f"   This might indicate where the hang occurs!")
            results[name] = False
            break
        except Exception as e:
            print(f"\n❌ Test '{name}' crashed: {e}")
            results[name] = False
    
    # Summary
    print("\n" + "="*70)
    print("  📊 SUMMARY")
    print("="*70)
    
    all_passed = all(results.values())
    
    for name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {name:20s} {status}")
    
    if all_passed:
        print("\n✅ All tests passed! Training should work.")
        print("   If training still hangs, the issue may be:")
        print("   - Batch size too large")
        print("   - Understanding module causing issues")
        print("   - Memory pressure")
        return 0
    else:
        print("\n❌ Some tests failed. Fix these issues first.")
        failed = [name for name, passed in results.items() if not passed]
        print(f"   Failed tests: {', '.join(failed)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())

