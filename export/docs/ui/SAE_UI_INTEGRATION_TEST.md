# SAE UI Integration Test Plan

## Test Status

✅ **SAE Training Works!**
- Successfully trained SAE on layer 0
- SAE saved to: `~/.cache/nanochat/sae_models/d12/layer_0_sae.pt`
- SAE loads and processes activations correctly

## Next: UI Integration

To connect SAEs to the UI, we need to:

1. **Load SAEs in exploration server**
   - Load trained SAEs when server starts
   - Store in WorkerPool or global state

2. **Extract features during chat**
   - Add hooks to capture activations during generation
   - Run activations through SAE to get features
   - Return features in chat response or status endpoint

3. **Update UI to display features**
   - Features tab should show active features
   - Heatmap should visualize features
   - Feature list should show top active features

## Quick Test Approach

For now, let's test with a simple approach:
1. Load SAE in exploration server
2. Add a test endpoint that observes/reads features from a sample activation
3. Verify the UI can receive and display features

This will verify the connection works before doing full real-time observation.

## Current Status

- ✅ SAE module created
- ✅ SAE training script works
- ✅ SAE trained and saved
- ⏳ UI integration (next step)

Ready to integrate SAEs into the exploration server!

