# Library Materials → Training Data Integration

**Date:** 2025-12-22  
**Status:** ✅ Complete  
**Goal:** Ensure library materials discussed with model get added to training data (like parquet files)

---

## Implementation

### Backend Endpoints Added

1. **`POST /exploration/library/{material_id}/add-to-training`**
   - Converts library material file to parquet format
   - Adds to `{base_dir}/base_data/` as `shard_XXXXX.parquet`
   - Updates material metadata to track training shards
   - Returns shard name and path

2. **`POST /exploration/library/add-conversation-to-training`**
   - Converts conversation text to parquet format
   - Adds to training data automatically
   - Can link to material_id if provided
   - Returns shard name and path

### Frontend Features Added

1. **"Add to Training" Button**
   - Shows on materials that have file_path but aren't in training yet
   - Converts material to parquet when clicked
   - Updates UI to show "✅ In training data" status

2. **Auto-Conversion on Save**
   - When conversations are saved, they're automatically added to training data
   - Happens silently in background (doesn't block if it fails)
   - Format: "User: ...\n\nAssistant: ..."

3. **Training Status Display**
   - Materials show "✅ In training data" if already converted
   - Shows which shards were created
   - Tracks when materials were added

---

## How It Works

### Manual Addition
1. User adds material to library (with file path)
2. User clicks "Add to Training" button
3. Backend reads file, converts to parquet, saves to `base_data/`
4. Material marked as `in_training_data: true`
5. Next training run will include this shard

### Automatic Addition (Conversations)
1. User discusses library material with model
2. Conversation is saved (via "Save & New" or auto-save)
3. Frontend automatically calls `add-conversation-to-training`
4. Conversation text converted to parquet
5. Added to training data automatically
6. Linked to material if material_id provided

---

## Data Flow

```
Library Material (file)
    ↓
[Add to Training Button]
    ↓
Read file → Convert to parquet → Save to base_data/
    ↓
Next training run includes this shard
```

```
Conversation about Material
    ↓
[Save Conversation]
    ↓
Auto-convert to parquet → Save to base_data/
    ↓
Next training run includes this conversation
```

---

## Files Modified

1. `scripts/exploration_server.py`
   - Added `add-to-training` endpoint
   - Added `add-conversation-to-training` endpoint
   - Uses `create_parquet_from_text()` from `dev/create_custom_parquet.py`

2. `nanochat/exploration_ui.html`
   - Added "Add to Training" button
   - Added training status display
   - Added auto-conversion on conversation save
   - Added `addMaterialToTraining()` function
   - Added `addConversationToTraining()` function

---

## Usage

### Adding a Material to Training
1. Add material to library (with file path)
2. Click "Add to Training" button
3. Material is converted and ready for next training run

### Automatic (Conversations)
- Just discuss materials with the model
- Save conversations normally
- They're automatically added to training data

---

## Notes

- Uses same parquet format as existing training data
- Shards are numbered sequentially
- Materials can be added multiple times (creates new shards)
- Conversations are automatically formatted as "User: ...\n\nAssistant: ..."
- All training data goes to `{base_dir}/base_data/` (same as parquet files)

---

**Status:** ✅ Complete - Library materials can now be added to training data

