# UI Test Plan - Exploration Interface

## Components to Test

### 1. Server & Basic Loading
- [ ] Server is running
- [ ] UI loads at http://localhost:8001
- [ ] No console errors
- [ ] All CSS loads correctly

### 2. Header & Status
- [ ] Header displays correctly
- [ ] Training status indicator shows correct state
- [ ] Status text updates correctly
- [ ] Status polling works (updates every 2 seconds)

### 3. Sidebar Tabs
- [ ] Understanding tab switches correctly
- [ ] Features tab switches correctly
- [ ] Explorer tab switches correctly
- [ ] Active tab is highlighted
- [ ] Tab content displays correctly

### 4. Understanding Tab
- [ ] Displays content when data available
- [ ] Shows "Training Complete" message when no data
- [ ] Learning pattern displays correctly
- [ ] Layer activations display correctly
- [ ] Concerns display correctly
- [ ] Health status displays correctly
- [ ] Bias check displays correctly
- [ ] Activation statistics display correctly
- [ ] All formatting is correct

### 5. Features Tab
- [ ] Heatmap canvas renders
- [ ] "No features active yet" message shows
- [ ] Placeholder content displays correctly

### 6. Explorer Tab
- [ ] Feature search input works
- [ ] "Enter a Feature ID" message shows
- [ ] Node map canvas renders
- [ ] Placeholder content displays correctly

### 7. Chat Area
- [ ] Chat container scrolls correctly
- [ ] Input field is visible and functional
- [ ] Send button works
- [ ] Messages display correctly
- [ ] Chat with model works (if model available)
- [ ] Streaming responses work
- [ ] Error handling works

### 8. Responsive Design
- [ ] Sidebar resizes correctly
- [ ] Chat area resizes correctly
- [ ] Scrolling works in all areas
- [ ] No horizontal overflow

### 9. API Endpoints
- [ ] /health returns correct status
- [ ] /exploration/status returns data
- [ ] /chat/completions works
- [ ] Error handling for missing endpoints

