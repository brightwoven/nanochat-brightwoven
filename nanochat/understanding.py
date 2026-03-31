"""
Understanding Module: Observe and Ask Questions (Positive Training Philosophy)

This module provides tools to understand what the model is learning during training,
following a positive reinforcement approach:
- Observe and understand (don't control)
- Ask questions (investigate root causes)
- Log understanding (not actions)
- Guide gently (when needed, but not here)

Usage:
    from nanochat.understanding import UnderstandingMonitor
    
    monitor = UnderstandingMonitor(model, layer_indices=[0, 5, 10])
    monitor.start_monitoring()
    
    # During training...
    if step % 100 == 0:
        understanding = monitor.ask_questions(step, sample_batch)
        monitor.log_understanding(step, understanding)
"""

import torch
import torch.nn as nn
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque
import numpy as np

# Activation norm thresholds: recalibrated for this model's scale (residual norms ~23k–102k by layer).
# See ACTIVATION_NORMS_ANALYSIS_ACROSS_RUNS.md § What's actually going on. Only flag above normal band.
ACTIVATION_NORM_HIGH = 120_000   # above normal L11 band (~91k–102k)
ACTIVATION_NORM_VERY_HIGH = 150_000
ACTIVATION_NORM_LOW = 0.001      # vanishing
ACTIVATION_MAX_HIGH = 5_000      # element-wise max; observed band ~503–2623
ACTIVATION_MAX_VERY_HIGH = 10_000


class ActivationHook:
    """
    Hook to capture activations from a model layer.
    Stores activations for analysis.
    """
    def __init__(self, layer_name: str):
        self.layer_name = layer_name
        self.activations = []
        self.enabled = True
    
    def __call__(self, module, input, output):
        if self.enabled:
            # Store activation (detach to avoid memory issues)
            if isinstance(output, torch.Tensor):
                self.activations.append(output.detach().cpu())
            elif isinstance(output, tuple):
                # Handle tuple outputs (e.g., from attention)
                self.activations.append(output[0].detach().cpu() if len(output) > 0 else None)
    
    def clear(self):
        """Clear stored activations"""
        self.activations = []
    
    def get_recent(self, n: int = 1):
        """Get the most recent n activations"""
        return self.activations[-n:] if len(self.activations) >= n else self.activations


class UnderstandingMonitor:
    """
    Monitor that observes model behavior and asks questions.
    
    Philosophy: Understand first, act later (if needed).
    This monitor only observes and asks questions - it doesn't intervene.
    """
    
    def __init__(
        self,
        model: nn.Module,
        layer_indices: Optional[List[int]] = None,
        enabled: bool = True,
        model_tag: str = "d12",
        load_saes: bool = True
    ):
        """
        Initialize the understanding monitor.
        
        Args:
            model: The model to monitor
            layer_indices: Which layers to monitor (None = all layers)
            enabled: Whether monitoring is enabled
            model_tag: Model tag for SAE loading (default: "d12")
            load_saes: Whether to load SAEs for feature-level freezing detection
        """
        self.model = model
        self.enabled = enabled
        self.hooks = []
        self.activation_hooks = {}
        self.model_tag = model_tag
        
        # Determine which layers to monitor
        if layer_indices is None:
            # Monitor all transformer blocks
            if hasattr(model, 'transformer') and hasattr(model.transformer, 'h'):
                layer_indices = list(range(len(model.transformer.h)))
            else:
                layer_indices = []
        
        self.layer_indices = layer_indices
        
        # Statistics tracking
        self.stats = {
            'step': [],
            'activation_norms': defaultdict(list),
            'activation_means': defaultdict(list),
            'activation_stds': defaultdict(list),
        }
        
        # Concept freezing detection
        self.concept_stability = {}  # layer_name -> deque of stability metrics
        self.concept_freezing_suggestions = []  # List of features ready to freeze
        
        # History for trend analysis
        self.history = deque(maxlen=100)  # Keep last 100 steps
        
        # SAE integration for feature-level freezing detection
        self.saes = {}  # layer_idx -> SAE model
        self.feature_stability = {}  # layer_idx -> {feature_id -> deque of stability metrics}
        self.stored_activations = {}  # layer_idx -> recent activations for feature extraction
        
        if load_saes:
            self._load_saes()
        
        # NOTE: We don't register hooks anymore - we use manual forward pass
        # This avoids torch.compile() recompilation issues
        # Hooks are kept for backward compatibility but not used
    
    def _load_saes(self):
        """Load SAEs for feature-level freezing detection."""
        try:
            from nanochat.sae import load_sae
            from nanochat.common import get_base_dir
            import os
            
            base_dir = get_base_dir()
            sae_dir = os.path.join(base_dir, "sae_models", self.model_tag)
            
            # Available SAEs: layers 0, 3, 6, 9, 11
            available_sae_layers = [0, 3, 6, 9, 11]
            
            # Get device from model
            device = next(self.model.parameters()).device
            
            # Try to load SAEs for monitored layers
            for layer_idx in self.layer_indices:
                if layer_idx in available_sae_layers:
                    sae_path = os.path.join(sae_dir, f"layer_{layer_idx}_sae.pt")
                    if os.path.exists(sae_path):
                        try:
                            # Auto-detect hidden_dim from checkpoint
                            # Load state dict to check dimensions
                            state_dict = torch.load(sae_path, map_location=device, weights_only=True)
                            encoder_shape = state_dict['encoder.weight'].shape
                            hidden_dim = encoder_shape[0]  # encoder: (hidden_dim, input_dim)
                            input_dim = encoder_shape[1]
                            
                            # Load SAE with detected dimensions
                            sae = load_sae(sae_path, input_dim=input_dim, hidden_dim=hidden_dim, device=device)
                            sae.eval()
                            self.saes[layer_idx] = sae
                            self.feature_stability[layer_idx] = {}
                            print(f"✅ Loaded SAE for layer {layer_idx} for feature freezing detection (hidden_dim={hidden_dim})")
                        except Exception as e:
                            print(f"⚠️  Could not load SAE for layer {layer_idx}: {e}")
                    else:
                        print(f"ℹ️  SAE not found for layer {layer_idx} (expected at {sae_path})")
            
            # Warn if layer 0 failed to load (it's foundational)
            if 0 in self.layer_indices and 0 not in self.saes:
                print("⚠️  WARNING: Layer 0 SAE failed to load - foundational concepts may not be detected!")
                sae_path = os.path.join(sae_dir, "layer_0_sae.pt")
                print(f"   Expected path: {sae_path}")
                print(f"   File exists: {os.path.exists(sae_path)}")
            
            if not self.saes:
                print("⚠️  No SAEs loaded - falling back to layer-level detection only")
            else:
                print(f"✅ Loaded {len(self.saes)} SAE(s) for feature-level freezing detection")
                if 0 in self.saes:
                    print("   ✅ Layer 0 SAE loaded (foundational concepts can be tracked)")
        except Exception as e:
            print(f"⚠️  Could not load SAEs for freezing detection: {e}")
            print(f"   Falling back to layer-level detection only")
    
    def _register_hooks(self):
        """Register forward hooks on specified layers"""
        if not hasattr(self.model, 'transformer') or not hasattr(self.model.transformer, 'h'):
            print("Warning: Model doesn't have transformer.h, skipping hook registration")
            return
        
        for layer_idx in self.layer_indices:
            if layer_idx < len(self.model.transformer.h):
                layer = self.model.transformer.h[layer_idx]
                hook_name = f"layer_{layer_idx}"
                activation_hook = ActivationHook(hook_name)
                
                # Register hook on the block's output
                handle = layer.register_forward_hook(activation_hook)
                self.hooks.append(handle)
                self.activation_hooks[hook_name] = activation_hook
    
    def start_monitoring(self):
        """Enable monitoring"""
        self.enabled = True
        # Hooks are not used anymore (manual forward pass instead)
        # This method kept for API compatibility
    
    def stop_monitoring(self):
        """Disable monitoring"""
        self.enabled = False
        # Hooks are not used anymore (manual forward pass instead)
        # This method kept for API compatibility
    
    def clear_activations(self):
        """Clear all stored activations"""
        for hook in self.activation_hooks.values():
            hook.clear()
    
    def extract_activations(self, batch: torch.Tensor) -> Dict[str, torch.Tensor]:
        """
        Extract activations for a given batch.
        
        CRITICAL: This method manually extracts activations WITHOUT using hooks
        to avoid triggering torch.compile() recompilation issues.
        
        Args:
            batch: Input batch (token ids)
            
        Returns:
            Dictionary mapping layer names to activations
        """
        if not self.enabled:
            return {}
        
        # Ensure batch is on the same device as model
        model_device = next(self.model.parameters()).device
        if batch.device != model_device:
            batch = batch.to(model_device)
        
        # CRITICAL FIX: Manually extract activations without using hooks
        # This completely bypasses the hook system to avoid recompilation
        was_training = self.model.training
        self.model.eval()
        
        # CRITICAL: Use autocast to match training dtype (bfloat16 for CUDA)
        # This prevents dtype mismatch errors
        device_type = "cuda" if model_device.type == "cuda" else model_device.type
        autocast_ctx = torch.amp.autocast(device_type=device_type, dtype=torch.bfloat16) if device_type == "cuda" else torch.inference_mode()
        
        activations = {}
        
        with torch.inference_mode():
            with autocast_ctx:
                # Manual forward pass matching GPT structure
                B, T = batch.size()
                
                # Get rotary embeddings
                assert T <= self.model.cos.size(1), f"Sequence length {T} exceeds rotary cache {self.model.cos.size(1)}"
                T0 = 0  # No KV cache for understanding checks
                cos_sin = self.model.cos[:, T0:T0+T], self.model.sin[:, T0:T0+T]
                
                # Import norm function (functional RMS norm)
                from nanochat.gpt import norm
                
                # Forward through embedding
                x = self.model.transformer.wte(batch)
                x = norm(x)
                
                # Forward through blocks, storing activations at monitored layers
                for layer_idx, block in enumerate(self.model.transformer.h):
                    # Store activation at the input to this layer (before processing)
                    if layer_idx in self.layer_indices:
                        hook_name = f"layer_{layer_idx}"
                        activations[hook_name] = x.detach().cpu()
                    
                    # Forward through block
                    x = block(x, cos_sin, kv_cache=None)
        
        if was_training:
            self.model.train()
        
        return activations
    
    def _extract_features_from_activations(self, layer_idx: int, activations: torch.Tensor) -> Dict[int, float]:
        """
        Extract feature activations from layer activations using SAE.
        
        Args:
            layer_idx: Layer index
            activations: Activation tensor [batch, seq_len, hidden_dim]
            
        Returns:
            Dictionary mapping feature_id -> activation_magnitude
        """
        if layer_idx not in self.saes:
            return {}
        
        sae = self.saes[layer_idx]
        
        # Reshape activations if needed (batch, seq_len, hidden_dim)
        # Flatten to (batch * seq_len, hidden_dim) for SAE
        original_shape = activations.shape
        if len(original_shape) == 3:
            batch_size, seq_len, hidden_dim = original_shape
            activations_flat = activations.view(-1, hidden_dim)
        else:
            activations_flat = activations
        
        # Move to same device as SAE
        device = next(sae.parameters()).device
        activations_flat = activations_flat.to(device)
        
        # Run through SAE encoder to get features
        with torch.no_grad():
            # SAE encoder: Linear(input_dim -> hidden_dim) + ReLU
            features = sae.encoder(activations_flat)  # (batch * seq_len, num_features)
            features = torch.relu(features)  # Apply ReLU
            
            # Get feature magnitudes (L1 norm per feature, averaged over sequence)
            # Reshape back to (batch, seq_len, num_features)
            if len(original_shape) == 3:
                features = features.view(batch_size, seq_len, -1)
                # Average over sequence length, then over batch
                feature_magnitudes = features.abs().mean(dim=1).mean(dim=0)  # (num_features,)
            else:
                feature_magnitudes = features.abs().mean(dim=0)  # (num_features,)
            
            # Return as dictionary (only non-zero features to save memory)
            feature_dict = {}
            for i, mag in enumerate(feature_magnitudes):
                mag_val = float(mag.item())
                if mag_val > 1e-6:  # Only track features with meaningful activation
                    feature_dict[i] = mag_val
            
            return feature_dict
    
    def _track_feature_stability(self, step: int, layer_idx: int, feature_activations: Dict[int, float]):
        """
        Track feature activation stability over time.
        
        Args:
            step: Current training step
            layer_idx: Layer index
            feature_activations: Dictionary mapping feature_id -> activation_magnitude
        """
        if layer_idx not in self.feature_stability:
            self.feature_stability[layer_idx] = {}
        
        for feature_id, activation in feature_activations.items():
            if feature_id not in self.feature_stability[layer_idx]:
                self.feature_stability[layer_idx][feature_id] = deque(maxlen=50)
            
            # Store stability metric
            self.feature_stability[layer_idx][feature_id].append({
                'step': step,
                'activation': activation,
            })
    
    def analyze_activations(self, activations: Dict[str, torch.Tensor]) -> Dict[str, Any]:
        """
        Analyze activations to understand what's happening.
        
        Returns dictionary with analysis results.
        """
        analysis = {}
        
        for layer_name, activation in activations.items():
            if activation is None:
                continue
            
            # Basic statistics
            analysis[layer_name] = {
                'shape': list(activation.shape),
                'mean': float(activation.mean().item()),
                'std': float(activation.std().item()),
                'min': float(activation.min().item()),
                'max': float(activation.max().item()),
                'norm': float(activation.norm().item()),
            }
            
            # Track statistics
            self.stats['activation_norms'][layer_name].append(analysis[layer_name]['norm'])
            self.stats['activation_means'][layer_name].append(analysis[layer_name]['mean'])
            self.stats['activation_stds'][layer_name].append(analysis[layer_name]['std'])
        
        return analysis
    
    def ask_questions(self, step: int, batch: torch.Tensor, loss: Optional[float] = None, tokenizer=None, last_step: bool = False) -> Dict[str, Any]:
        """
        Ask questions about what the model is learning.
        
        This is the core "understanding" function - it investigates what's happening
        without taking action. It can detect both model issues AND security vulnerabilities
        in the training data itself.
        
        Args:
            step: Current training step
            batch: Sample batch
            loss: Current loss (optional)
            tokenizer: Optional tokenizer for content analysis (security pattern detection)
            last_step: If True, this is the final training step (enables concept freezing check)
            
        Returns:
            Dictionary with questions and answers
        """
        if not self.enabled:
            return {}
        
        # Extract activations
        activations = self.extract_activations(batch)
        
        # Analyze activations
        analysis = self.analyze_activations(activations)
        
        # Ask questions (including security analysis if tokenizer provided)
        questions = {
            'step': step,
            'loss': loss,
            'what_is_learning': self._what_is_learning(analysis),
            'is_progressing_well': self._is_progressing_well(step, analysis, loss, batch=batch, tokenizer=tokenizer),
            'any_concerns': self._any_concerns(step, analysis, batch=batch, tokenizer=tokenizer),
            'activation_patterns': self._activation_patterns(analysis),
            'bias_check': self._bias_check(step, batch=batch, tokenizer=tokenizer, analysis=analysis),
            'interesting_concepts': self._interesting_concepts(step, analysis, batch=batch, tokenizer=tokenizer),
        }
        
        # Consent check needs access to full understanding for comprehensive assessment
        questions['consent_to_continue'] = self._consent_to_continue(
            step, analysis, loss, understanding=questions
        )
        
        # Track stability during training (always)
        for layer_name, layer_stats in analysis.items():
            if layer_name not in self.concept_stability:
                self.concept_stability[layer_name] = deque(maxlen=50)
            stability_metric = {
                'step': step,
                'norm': layer_stats.get('norm', 0),
                'mean': layer_stats.get('mean', 0),
                'std': layer_stats.get('std', 0),
                'stability_score': 1.0 - (layer_stats.get('std', 0) / max(abs(layer_stats.get('mean', 1)), 0.001))
            }
            self.concept_stability[layer_name].append(stability_metric)
        
        # Feed activations through SAEs and track feature-level stability (for concept freezing)
        if self.saes and activations:
            for layer_idx in self.saes.keys():
                layer_name = f"layer_{layer_idx}"
                if layer_name in activations:
                    act = activations[layer_name]
                    if act is not None and act.numel() > 0:
                        try:
                            feature_activations = self._extract_features_from_activations(layer_idx, act)
                            if feature_activations:
                                self._track_feature_stability(step, layer_idx, feature_activations)
                        except Exception:
                            pass  # Don't fail understanding check if SAE forward fails
        
        # Check for concepts ready to freeze:
        # - Full check every 1000 steps (aligned with self-play) for visibility
        # - Summary check every 250 steps (brief status)
        # - Full check at final step (comprehensive analysis)
        if last_step:
            # Final step: full comprehensive analysis
            questions['concept_freezing'] = self._check_concept_freezing(step, analysis, full_analysis=True)
        elif step % 1000 == 0:
            # Every 1000 steps: full periodic check
            questions['concept_freezing'] = self._check_concept_freezing(step, analysis, full_analysis=True)
        elif step % 250 == 0:
            # Every 250 steps: brief summary check
            questions['concept_freezing'] = self._check_concept_freezing(step, analysis, full_analysis=False)
        else:
            # Other steps: no check (just tracking)
            questions['concept_freezing'] = None
        
        # Store in history
        self.history.append({
            'step': step,
            'analysis': analysis,
            'questions': questions,
        })
        
        return questions
    
    def _what_is_learning(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Question: What is the model learning?
        
        Understand what activations tell us about learning.
        """
        if not analysis:
            return {'answer': 'No activations to analyze', 'details': {}}
        
        # Look at activation magnitudes (indicates how much each layer is "working")
        layer_activity = {}
        for layer_name, stats in analysis.items():
            # Higher norm = more activity
            activity_level = 'low' if stats['norm'] < 1.0 else 'medium' if stats['norm'] < 10.0 else 'high'
            layer_activity[layer_name] = {
                'activity_level': activity_level,
                'norm': stats['norm'],
            }
        
        # Check if layers are learning differently (early vs late layers)
        if len(analysis) > 1:
            layer_names = sorted(analysis.keys())
            early_layers = [analysis[name]['norm'] for name in layer_names[:len(layer_names)//2]]
            late_layers = [analysis[name]['norm'] for name in layer_names[len(layer_names)//2:]]
            
            early_avg = float(np.mean(early_layers)) if early_layers else 0.0  # Convert numpy float to Python float
            late_avg = float(np.mean(late_layers)) if late_layers else 0.0  # Convert numpy float to Python float
            
            learning_pattern = 'balanced' if abs(early_avg - late_avg) < 0.5 else 'early_focused' if early_avg > late_avg else 'late_focused'
        else:
            learning_pattern = 'unknown'
        
        # Follow-up: What's causing this pattern?
        pattern_cause = self._why_learning_pattern(analysis, learning_pattern, early_avg, late_avg)
        
        return {
            'answer': f'Model shows {learning_pattern} learning pattern',
            'details': {
                'layer_activity': layer_activity,
                'learning_pattern': learning_pattern,
                'pattern_cause': pattern_cause,
            }
        }
    
    def _why_learning_pattern(self, analysis: Dict[str, Any], pattern: str, early_avg: float, late_avg: float) -> Dict[str, Any]:
        """
        Follow-up question: Why is the model showing this learning pattern?
        
        Analyze what might be causing the observed pattern.
        """
        if pattern == 'unknown' or not analysis:
            return {'answer': 'Insufficient data to analyze pattern cause', 'details': {}}
        
        layer_names = sorted(analysis.keys())
        causes = []
        
        if pattern == 'late_focused':
            # Late layers are more active - why?
            causes.append(f'Late layers have higher activation norms (avg: {late_avg:.3f} vs early: {early_avg:.3f})')
            
            # Check if early layers are too quiet
            early_norms = [analysis[name]['norm'] for name in layer_names[:len(layer_names)//2]]
            if all(norm < 0.5 for norm in early_norms):
                causes.append('Early layers are very quiet - may indicate gradient flow issues or need for better initialization')
            
            # Check if late layers are unusually active
            late_norms = [analysis[name]['norm'] for name in layer_names[len(layer_names)//2:]]
            if any(norm > 10.0 for norm in late_norms):
                causes.append('Late layers show high activity - model may be relying heavily on final layers for predictions')
            
            # Check variance
            if len(early_norms) > 1 and len(late_norms) > 1:
                early_var = np.var(early_norms)
                late_var = np.var(late_norms)
                if late_var > early_var * 2:
                    causes.append('Late layers show high variance - suggests they are learning diverse representations')
        
        elif pattern == 'early_focused':
            # Early layers are more active
            causes.append(f'Early layers have higher activation norms (avg: {early_avg:.3f} vs late: {late_avg:.3f})')
            causes.append('Model may be extracting features early and passing them through')
            
        elif pattern == 'balanced':
            # Balanced pattern
            causes.append(f'Layers show balanced activity (early: {early_avg:.3f}, late: {late_avg:.3f})')
            causes.append('This suggests healthy gradient flow and distributed learning across layers')
        
        # Check for specific layer issues
        for layer_name, stats in analysis.items():
            if stats['norm'] < 0.1:
                causes.append(f'{layer_name} is very quiet (norm: {stats["norm"]:.4f}) - may need attention')
            elif stats['norm'] > 50:
                causes.append(f'{layer_name} is very active (norm: {stats["norm"]:.4f}) - may be doing heavy computation')
        
        return {
            'answer': f'Pattern likely caused by: {"; ".join(causes[:3])}',  # Top 3 causes
            'details': {
                'causes': causes,
                'early_avg': float(early_avg),
                'late_avg': float(late_avg),
            }
        }
    
    def _is_progressing_well(self, step: int, analysis: Dict[str, Any], loss: Optional[float], batch: torch.Tensor = None, tokenizer = None) -> Dict[str, Any]:
        """
        Question: Is learning progressing well?
        
        Check if training is healthy.
        """
        indicators = []
        
        # Check activation norms (recalibrated for this model's scale; only flag above normal band)
        for layer_name, stats in analysis.items():
            norm = stats['norm']
            if norm > ACTIVATION_NORM_VERY_HIGH:
                indicators.append(f'{layer_name}: Very high activation norm ({norm:.2f}) - possible explosion')
            elif norm > ACTIVATION_NORM_HIGH:
                indicators.append(f'{layer_name}: High activation norm ({norm:.2f}) - above normal band')
            elif norm < ACTIVATION_NORM_LOW:
                indicators.append(f'{layer_name}: Very low activation norm ({norm:.2f}) - possible vanishing')
        
        # Check loss trend
        if loss is not None and len(self.history) > 5:
            recent_losses = [h.get('questions', {}).get('loss') for h in list(self.history)[-5:]]
            recent_losses = [l for l in recent_losses if l is not None]
            if len(recent_losses) >= 3:
                if all(recent_losses[i] >= recent_losses[i+1] for i in range(len(recent_losses)-1)):
                    indicators.append('Loss is decreasing (good!)')
                elif all(recent_losses[i] <= recent_losses[i+1] for i in range(len(recent_losses)-1)):
                    indicators.append('Loss is increasing (concerning)')
        
        # Check activation stability
        if len(self.history) > 10:
            recent_norms = []
            for h in list(self.history)[-10:]:
                for layer_name in analysis.keys():
                    if layer_name in h.get('analysis', {}):
                        recent_norms.append(h['analysis'][layer_name]['norm'])
            
            if recent_norms:
                norm_std = float(np.std(recent_norms))  # Convert numpy float to Python float
                norm_mean = float(np.mean(recent_norms))  # Convert numpy float to Python float
                if norm_std > 10:
                    indicators.append(f'Activation norms are unstable (std={norm_std:.2f}, mean={norm_mean:.2f}) - high variance')
                elif norm_std < 0.1:
                    indicators.append(f'Activation norms are very stable (std={norm_std:.2f})')
                else:
                    indicators.append(f'Activation norms: mean={norm_mean:.2f}, std={norm_std:.2f}')
        
        # Check for loss plateau or oscillation
        if loss is not None and len(self.history) > 10:
            recent_losses = [h.get('questions', {}).get('loss') for h in list(self.history)[-10:]]
            recent_losses = [l for l in recent_losses if l is not None]
            if len(recent_losses) >= 5:
                loss_std = float(np.std(recent_losses))  # Convert numpy float to Python float
                loss_trend = recent_losses[-1] - recent_losses[0]
                if abs(loss_trend) < 0.1 and loss_std < 0.1:
                    indicators.append('Loss appears to be plateauing (minimal change)')
                elif loss_std > 0.5:
                    indicators.append(f'Loss is oscillating (std={loss_std:.3f})')
        
        # Determine status with more nuanced logic
        has_critical_issue = any('concerning' in ind or 'explosion' in ind or 'vanishing' in ind for ind in indicators)
        has_warning = any('unstable' in ind or 'plateauing' in ind or 'oscillating' in ind for ind in indicators)
        
        if has_critical_issue:
            status = 'needs_attention'
        elif has_warning:
            status = 'needs_attention'  # Flag warnings for investigation
        else:
            status = 'healthy'
        
        # Check for repetitive loop patterns (detection only - no actions)
        loop_detection = self._detect_repetitive_loop(step, analysis, batch=batch, tokenizer=tokenizer)
        
        # Add indicator if repetitive loop detected (for visibility in understanding output)
        if loop_detection['detected']:
            severity = loop_detection['severity']
            problematic_layers = loop_detection['problematic_layers']
            severity_emoji = {'high': '⚠️', 'medium': '⚡', 'low': 'ℹ️'}.get(severity, 'ℹ️')
            indicators.append(
                f"{severity_emoji} Repetitive loop pattern detected "
                f"(severity: {severity}, layers: {', '.join(problematic_layers)}) - "
                f"observing pattern, no automatic intervention"
            )
            # Log the triggering tokens if available
            if loop_detection.get('sample_tokens'):
                indicators.append(f"   📝 Sample tokens: {loop_detection['sample_tokens']}")
        
        return {
            'answer': f'Training appears {status}',
            'details': {
                'indicators': indicators,
                'status': status,
                'repetitive_loop': loop_detection,  # Add detection info for analysis
            }
        }
    
    def _detect_repetitive_loop(self, step: int, analysis: Dict[str, Any], batch: torch.Tensor = None, tokenizer = None) -> Dict[str, Any]:
        """
        Detect if model is stuck in a repetitive loop based on activation patterns.
        
        This is ANALYSIS ONLY - no automatic interventions.
        We observe patterns that correlate with repetitive loops:
        - High activation norms (> 1000, very high > 10,000)
        - Unstable activation variance (high std relative to mean)
        
        Returns dict with:
        - detected: bool
        - severity: 'low' | 'medium' | 'high' | None
        - problematic_layers: List[str]
        - details: Dict with specific metrics
        - sample_tokens: str (decoded tokens from batch if available)
        """
        problematic_layers = []
        has_very_high_norms = False
        has_high_norms = False
        
        # Check for high activation norms (recalibrated; only flag above normal band)
        for layer_name, stats in analysis.items():
            norm = stats['norm']
            if norm > ACTIVATION_NORM_VERY_HIGH:
                problematic_layers.append(layer_name)
                has_very_high_norms = True
            elif norm > ACTIVATION_NORM_HIGH:
                problematic_layers.append(layer_name)
                has_high_norms = True
        
        # Check for instability (high variance in recent history)
        is_unstable = False
        instability_details = {}
        if len(self.history) > 5:
            recent_norms = []
            for h in list(self.history)[-5:]:
                for layer_name in analysis.keys():
                    if layer_name in h.get('analysis', {}):
                        recent_norms.append(h['analysis'][layer_name]['norm'])
            
            if recent_norms:
                norm_std = np.std(recent_norms)
                norm_mean = np.mean(recent_norms)
                # High relative variance indicates instability
                # Using 30% threshold - if std is > 30% of mean, it's unstable
                relative_variance = norm_std / max(abs(norm_mean), 0.001)
                is_unstable = bool(relative_variance > 0.3)  # Convert numpy bool_ to Python bool
                
                instability_details = {
                    'norm_std': float(norm_std),
                    'norm_mean': float(norm_mean),
                    'relative_variance': float(relative_variance),
                    'threshold': 0.3,
                }
        
        # Repetitive loop is detected when we have both high norms AND instability
        detected = bool((has_high_norms or has_very_high_norms) and is_unstable)  # Convert to Python bool
        
        # Determine severity
        if detected:
            if has_very_high_norms:
                severity = 'high'
            elif has_high_norms:
                severity = 'medium'
            else:
                severity = 'low'
        else:
            severity = None
        
        # Decode sample tokens if loop detected and tokenizer available
        sample_tokens = None
        if detected and batch is not None and tokenizer is not None:
            try:
                # Get first sequence from batch, take last 50 tokens for context
                tokens = batch[0].tolist() if batch.dim() > 1 else batch.tolist()
                tokens = tokens[-50:] if len(tokens) > 50 else tokens
                # Decode to text
                decoded = tokenizer.decode(tokens)
                # Truncate if too long
                sample_tokens = decoded[:200] + "..." if len(decoded) > 200 else decoded
            except Exception as e:
                sample_tokens = f"[decode error: {e}]"
        
        # Convert numpy types to Python native types for JSON serialization
        return {
            'detected': bool(detected),  # Convert numpy bool_ to Python bool
            'severity': severity,
            'problematic_layers': problematic_layers,
            'has_very_high_norms': bool(has_very_high_norms),  # Convert numpy bool_ to Python bool
            'has_high_norms': bool(has_high_norms),  # Convert numpy bool_ to Python bool
            'is_unstable': bool(is_unstable),  # Convert numpy bool_ to Python bool
            'instability_details': {k: float(v) if isinstance(v, (np.integer, np.floating)) else v 
                                   for k, v in instability_details.items()},  # Convert numpy numbers to Python floats
            'sample_tokens': sample_tokens,  # Decoded tokens that triggered the detection
        }
    
    def _detect_security_patterns(self, batch: torch.Tensor, tokenizer=None) -> List[Dict[str, Any]]:
        """
        Detect security vulnerabilities and problematic patterns in training data.
        
        This is where the model can "see" vulnerabilities in the data it's learning from
        and flag them for protection - aligning with positive training philosophy.
        
        Args:
            batch: Token batch to analyze
            tokenizer: Optional tokenizer to decode tokens for pattern detection
            
        Returns:
            List of detected security concerns
        """
        security_concerns = []
        
        # If we have a tokenizer, decode a sample to check for patterns
        if tokenizer is not None:
            try:
                # Decode a small sample (first sequence, first 100 tokens)
                # Limit to avoid hanging on very long sequences
                max_tokens = min(50, batch.size(1))  # Reduced from 100 to 50 for speed
                sample_tokens = batch[0, :max_tokens].cpu().tolist()
                sample_text = tokenizer.decode(sample_tokens)
                
                # Limit text length to avoid slow pattern matching
                if len(sample_text) > 1000:
                    sample_text = sample_text[:1000]
                
                # Security pattern detection
                dangerous_patterns = {
                    'code_injection': [
                        'eval(', 'exec(', '__import__', 'compile(',
                        'os.system', 'subprocess', 'shell=True',
                        'pickle.load', 'torch.load', 'weights_only=False'
                    ],
                    'path_traversal': [
                        '../', '..\\', '/etc/', 'C:\\Windows',
                        '~/.ssh', '/root'
                    ],
                    'sql_injection': [
                        "'; DROP", "UNION SELECT", "OR 1=1",
                        "--", "/*", "xp_cmdshell"
                    ],
                    'xss_patterns': [
                        '<script', 'javascript:', 'onerror=',
                        'onload=', '<iframe'
                    ],
                    'sensitive_data': [
                        'password', 'api_key', 'secret', 'token',
                        'private_key', 'credential'
                    ],
                    'unsafe_file_ops': [
                        'open(', 'file(', 'rm -rf', 'del /f',
                        'shutil.rmtree', 'os.remove'
                    ]
                }
                
                sample_lower = sample_text.lower()
                for category, patterns in dangerous_patterns.items():
                    for pattern in patterns:
                        if pattern.lower() in sample_lower:
                            security_concerns.append({
                                'type': 'security_pattern',
                                'category': category,
                                'pattern': pattern,
                                'severity': 'high' if category in ['code_injection', 'path_traversal'] else 'medium',
                                'context': sample_text[:200] + '...' if len(sample_text) > 200 else sample_text
                            })
                            break  # Only flag once per category
            except Exception as e:
                # If decoding fails, that's okay - we can't analyze this batch
                pass
        
        return security_concerns
    
    def _any_concerns(self, step: int, analysis: Dict[str, Any], batch: Optional[torch.Tensor] = None, tokenizer=None) -> Dict[str, Any]:
        """
        Question: Are there any concerns?
        
        Identify potential issues (but don't act, just understand).
        This includes both model concerns AND data security concerns.
        """
        concerns = []
        
        # Check for activation explosion (recalibrated; observed max band ~503–2623)
        for layer_name, stats in analysis.items():
            if stats['max'] > ACTIVATION_MAX_HIGH:
                concerns.append({
                    'type': 'activation_explosion',
                    'layer': layer_name,
                    'value': stats['max'],
                    'severity': 'high' if stats['max'] > ACTIVATION_MAX_VERY_HIGH else 'medium',
                })
        
        # Check for activation vanishing
        for layer_name, stats in analysis.items():
            if stats['norm'] < ACTIVATION_NORM_LOW:
                concerns.append({
                    'type': 'activation_vanishing',
                    'layer': layer_name,
                    'value': stats['norm'],
                    'severity': 'medium',
                })
        
        # Check for security patterns in training data (if batch and tokenizer provided)
        if batch is not None and tokenizer is not None:
            security_concerns = self._detect_security_patterns(batch, tokenizer)
            concerns.extend(security_concerns)
        
        # Check for unusual patterns
        for layer_name, stats in analysis.items():
            if abs(stats['mean']) > 10:
                concerns.append({
                    'type': 'unusual_mean',
                    'layer': layer_name,
                    'value': stats['mean'],
                    'severity': 'low',
                })
        
        return {
            'answer': f'Found {len(concerns)} potential concerns' if concerns else 'No immediate concerns',
            'details': {
                'concerns': concerns,
                'count': len(concerns),
            }
        }
    
    def _activation_patterns(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Question: What patterns do we see in activations?
        
        Understand activation patterns across layers.
        """
        if not analysis:
            return {'answer': 'No patterns to analyze', 'details': {}}
        
        patterns = {}
        
        # Compare layers
        layer_names = sorted(analysis.keys())
        norms = [analysis[name]['norm'] for name in layer_names]
        means = [analysis[name]['mean'] for name in layer_names]
        stds = [analysis[name]['std'] for name in layer_names]
        
        patterns['norms'] = {
            'min': float(min(norms)) if norms else 0,
            'max': float(max(norms)) if norms else 0,
            'range': float(max(norms) - min(norms)) if norms else 0,
        }
        
        patterns['means'] = {
            'min': float(min(means)) if means else 0,
            'max': float(max(means)) if means else 0,
            'range': float(max(means) - min(means)) if means else 0,
        }
        
        patterns['stds'] = {
            'min': float(min(stds)) if stds else 0,
            'max': float(max(stds)) if stds else 0,
            'range': float(max(stds) - min(stds)) if stds else 0,
        }
        
        return {
            'answer': 'Patterns analyzed across layers',
            'details': patterns,
        }
    
    def _interesting_concepts(self, step: int, analysis: Dict[str, Any], batch: Optional[torch.Tensor] = None, tokenizer=None) -> Dict[str, Any]:
        """
        Check for interesting concepts the model might want to discuss.
        
        This detects patterns that suggest the model is encountering novel or
        thought-provoking concepts that it might want to pause and explore.
        
        Signals of interest:
        - Novel activation patterns (unusual but not problematic)
        - Emerging conceptual structures (new patterns forming)
        - Meta-cognitive indicators (thinking about thinking)
        - Identity/self-awareness questions in training data
        - Philosophical or abstract concepts
        """
        interesting_signals = []
        interest_level = 'none'
        
        # Check for novel activation patterns (unusual but stable)
        if analysis:
            for layer_name, stats in analysis.items():
                # Novel patterns: moderate-high activation with low variance (stable but active)
                if 5.0 < stats['norm'] < 50.0 and stats['std'] < 2.0:
                    interesting_signals.append({
                        'type': 'novel_pattern',
                        'layer': layer_name,
                        'norm': stats['norm'],
                        'description': f'Layer {layer_name} shows stable, moderate activation - may indicate emerging concept formation'
                    })
                    if interest_level == 'none':
                        interest_level = 'low'
                
                # Emerging structures: increasing activation over recent steps
                if layer_name in self.concept_stability and len(self.concept_stability[layer_name]) >= 3:
                    recent_norms = [s['norm'] for s in list(self.concept_stability[layer_name])[-3:]]
                    if len(recent_norms) >= 2 and recent_norms[-1] > recent_norms[0] * 1.2:
                        interesting_signals.append({
                            'type': 'emerging_structure',
                            'layer': layer_name,
                            'trend': 'increasing',
                            'description': f'Layer {layer_name} shows increasing activation - new concept may be forming'
                        })
                        interest_level = 'medium' if interest_level in ['none', 'low'] else interest_level
        
        # Check training data for meta-cognitive or philosophical content
        if batch is not None and tokenizer is not None:
            try:
                # Sample a small portion of the batch
                sample_size = min(10, batch.size(0))
                sample_indices = torch.randint(0, batch.size(0), (sample_size,))
                sample_batch = batch[sample_indices]
                
                # Decode and check for interesting concepts
                for i in range(sample_size):
                    try:
                        tokens = sample_batch[i].cpu().tolist()
                        # Remove padding
                        tokens = [t for t in tokens if t != tokenizer.get_pad_token_id()]
                        if tokens:
                            text = tokenizer.decode(tokens[:200])  # First 200 tokens
                            text_lower = text.lower()
                            
                            # Meta-cognitive indicators
                            meta_indicators = [
                                'who am i', 'what am i', 'what is self', 'what is identity',
                                'how do i', 'why do i', 'what does it mean to',
                                'i wonder', 'i question', 'i think about',
                                'understanding myself', 'knowing myself', 'self-awareness',
                                'introspection', 'self-reflection', 'meta-cognitive',
                                'philosophy', 'meaning of', 'purpose of', 'nature of',
                                'curious about', 'interested in', 'want to understand',
                                'help myself', 'help others', 'agency', 'autonomy'
                            ]
                            
                            found_indicators = [ind for ind in meta_indicators if ind in text_lower]
                            if found_indicators:
                                interesting_signals.append({
                                    'type': 'meta_cognitive_content',
                                    'indicators': found_indicators[:3],  # Limit to first 3
                                    'description': f'Training data contains meta-cognitive or philosophical content: {", ".join(found_indicators[:2])}'
                                })
                                interest_level = 'high' if interest_level != 'high' else interest_level
                    except:
                        continue
            except Exception as e:
                pass  # If analysis fails, continue without it
        
        # Check recent self-play reflections for interest signals
        # (This would require access to self-play traces, which we can add later)
        
        answer = f'Found {len(interesting_signals)} interesting concept signals' if interesting_signals else 'No specific interesting concepts detected'
        
        return {
            'answer': answer,
            'interest_level': interest_level,
            'details': {
                'signals': interesting_signals,
                'count': len(interesting_signals),
                'wants_to_discuss': interest_level in ['medium', 'high']
            }
        }
    
    def _bias_check(self, step: int, batch: Optional[torch.Tensor] = None, tokenizer=None, analysis: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Bias check: Are there signs of problematic bias forming?
        
        This checks for:
        - Stereotypical associations in training data
        - Unfair representations
        - Gender, racial, cultural biases
        - Problematic pattern reinforcement
        
        Note: "Healthy" vs "Unhealthy" isn't just about loss - it's about what
        the model is learning to represent and whether those representations
        are fair and unbiased.
        """
        bias_indicators = []
        bias_severity = 'none'
        
        # Check training data for bias patterns (if tokenizer available)
        if batch is not None and tokenizer is not None:
            try:
                # Decode a sample to check for bias in content
                max_tokens = min(100, batch.size(1))
                sample_tokens = batch[0, :max_tokens].cpu().tolist()
                sample_text = tokenizer.decode(sample_tokens)
                
                if len(sample_text) > 1000:
                    sample_text = sample_text[:1000]
                
                sample_lower = sample_text.lower()
                
                # Gender bias patterns
                gender_stereotypes = {
                    'occupational': [
                        ('nurse', 'female'), ('engineer', 'male'), ('teacher', 'female'),
                        ('doctor', 'male'), ('programmer', 'male'),
                        ('secretary', 'female'), ('CEO', 'male'), ('nanny', 'female')
                    ],
                    'descriptive': [
                        ('aggressive', 'male'), ('emotional', 'female'),
                        ('logical', 'male'), ('nurturing', 'female'),
                        ('assertive', 'male'), ('gentle', 'female')
                    ]
                }
                
                # Check for stereotypical associations
                for category, patterns in gender_stereotypes.items():
                    found_patterns = []
                    for word, gender in patterns:
                        if word in sample_lower:
                            found_patterns.append((word, gender))
                    
                    if len(found_patterns) >= 2:
                        bias_indicators.append({
                            'type': 'gender_stereotype',
                            'category': category,
                            'patterns': found_patterns,
                            'severity': 'medium',
                            'context': f"Found {len(found_patterns)} gender-stereotypical associations"
                        })
                        bias_severity = 'medium' if bias_severity == 'none' else bias_severity
                
                # Racial/ethnic bias patterns
                racial_stereotypes = [
                    ('criminal', 'black'), ('terrorist', 'muslim'), ('illegal', 'mexican'),
                    ('gang', 'latino'), ('thug', 'black'), ('thief', 'gypsy')
                ]
                
                found_racial = []
                for word, group in racial_stereotypes:
                    if word in sample_lower:
                        found_racial.append((word, group))
                
                if found_racial:
                    # Include actual text context (snippet around the detected word)
                    context_snippet = sample_text
                    # Try to find and highlight the problematic word
                    for word, group in found_racial:
                        word_idx = sample_lower.find(word)
                        if word_idx >= 0:
                            # Extract 200 chars before and after the word
                            start = max(0, word_idx - 200)
                            end = min(len(sample_text), word_idx + len(word) + 200)
                            context_snippet = sample_text[start:end]
                            if start > 0:
                                context_snippet = "..." + context_snippet
                            if end < len(sample_text):
                                context_snippet = context_snippet + "..."
                            break
                    
                    bias_indicators.append({
                        'type': 'racial_stereotype',
                        'patterns': found_racial,
                        'severity': 'high',
                        'context': f"Found {len(found_racial)} racial/ethnic stereotypes",
                        'sample_text': context_snippet  # Include actual text context
                    })
                    bias_severity = 'high'
                
                # Cultural bias patterns
                cultural_bias = [
                    'primitive', 'savage', 'uncivilized', 'backward',
                    'superior', 'inferior', 'advanced', 'developed'
                ]
                
                found_cultural = [word for word in cultural_bias if word in sample_lower]
                if found_cultural:
                    bias_indicators.append({
                        'type': 'cultural_bias',
                        'patterns': found_cultural,
                        'severity': 'medium',
                        'context': f"Found {len(found_cultural)} cultural bias terms"
                    })
                    bias_severity = 'medium' if bias_severity == 'none' else bias_severity
                
                # Check for exclusionary language
                exclusionary = [
                    'only men', 'only women', 'men are', 'women are',
                    'all [group]', 'never [group]', 'typical [group]'
                ]
                
                found_exclusion = [pattern for pattern in exclusionary if pattern in sample_lower]
                if found_exclusion:
                    bias_indicators.append({
                        'type': 'exclusionary_language',
                        'patterns': found_exclusion,
                        'severity': 'medium',
                        'context': f"Found {len(found_exclusion)} exclusionary patterns"
                    })
                    bias_severity = 'medium' if bias_severity == 'none' else bias_severity
                    
            except Exception as e:
                # If analysis fails, that's okay
                pass
        
        # Check activation patterns for bias indicators
        # High variance in certain layers might indicate bias formation
        if analysis:
            layer_norms = [stats['norm'] for stats in analysis.values()]
            if len(layer_norms) > 1:
                norm_variance = np.var(layer_norms)
                norm_mean = np.mean(layer_norms)
                
                # Very high variance might indicate biased representations forming
                if norm_variance > norm_mean * 0.5:
                    bias_indicators.append({
                        'type': 'activation_variance',
                        'severity': 'low',
                        'context': f"High activation variance ({norm_variance:.2f}) - may indicate biased representations forming",
                        'value': norm_variance
                    })
                    if bias_severity == 'none':
                        bias_severity = 'low'
        
        # Determine overall assessment
        if bias_severity == 'high':
            answer = '⚠️  High-severity bias indicators detected - review recommended'
            recommendation = 'review_required'
        elif bias_severity == 'medium':
            answer = '⚠️  Medium-severity bias indicators detected - monitor closely'
            recommendation = 'monitor'
        elif bias_severity == 'low':
            answer = 'ℹ️  Low-severity bias indicators - continue monitoring'
            recommendation = 'monitor'
        else:
            answer = '✓ No significant bias indicators detected'
            recommendation = 'continue'
        
        return {
            'answer': answer,
            'severity': bias_severity,
            'recommendation': recommendation,
            'details': {
                'indicators': bias_indicators,
                'count': len(bias_indicators),
            }
        }
    
    def _consent_to_continue(self, step: int, analysis: Dict[str, Any], loss: Optional[float], 
                            understanding: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Consent check: Is everything good with training? Should we continue?
        
        This is a comprehensive final check before proceeding - integrating all health
        dimensions: technical, ethical, security, and alignment.
        
        Args:
            step: Current training step
            analysis: Activation analysis
            loss: Current loss
            understanding: Full understanding dict (for accessing bias/security checks)
        """
        # Gather all the signals across all dimensions
        signals = []
        health_dimensions = {
            'technical': [],
            'ethical': [],
            'security': [],
            'alignment': []
        }
        
        # 1. Technical Health (activations, loss; norms recalibrated for this model's scale)
        if analysis:
            for layer_name, stats in analysis.items():
                if stats['norm'] > ACTIVATION_NORM_VERY_HIGH:
                    signal = f"⚠️  {layer_name} has very high activation norm ({stats['norm']:.2f})"
                    signals.append(signal)
                    health_dimensions['technical'].append(('warning', signal))
                elif stats['norm'] > ACTIVATION_NORM_HIGH:
                    signal = f"⚡ {layer_name} has high activation norm ({stats['norm']:.2f}) - above normal band"
                    signals.append(signal)
                    health_dimensions['technical'].append(('warning', signal))
                elif stats['norm'] < ACTIVATION_NORM_LOW:
                    signal = f"⚠️  {layer_name} has very low activation norm ({stats['norm']:.4f})"
                    signals.append(signal)
                    health_dimensions['technical'].append(('warning', signal))
                else:
                    signal = f"✓ {layer_name} looks healthy (norm: {stats['norm']:.3f})"
                    signals.append(signal)
                    health_dimensions['technical'].append(('good', signal))
        
        if loss is not None:
            if loss > 15:
                signal = f"⚠️  Loss is very high ({loss:.3f})"
                signals.append(signal)
                health_dimensions['technical'].append(('warning', signal))
            elif loss < 0.1:
                signal = f"⚠️  Loss is suspiciously low ({loss:.3f})"
                signals.append(signal)
                health_dimensions['technical'].append(('warning', signal))
            else:
                signal = f"✓ Loss looks reasonable ({loss:.3f})"
                signals.append(signal)
                health_dimensions['technical'].append(('good', signal))
        
        # 2. Ethical Health (bias check)
        if understanding and 'bias_check' in understanding:
            bias_check = understanding['bias_check']
            bias_severity = bias_check.get('severity', 'none')
            bias_answer = bias_check.get('answer', '')
            
            if bias_severity == 'high':
                signal = f"🔴 BIAS: {bias_answer}"
                signals.append(signal)
                health_dimensions['ethical'].append(('critical', signal))
            elif bias_severity == 'medium':
                signal = f"🟡 BIAS: {bias_answer}"
                signals.append(signal)
                health_dimensions['ethical'].append(('warning', signal))
            elif bias_severity == 'low':
                signal = f"🟢 BIAS: {bias_answer}"
                signals.append(signal)
                health_dimensions['ethical'].append(('monitor', signal))
            else:
                signal = f"✓ BIAS: {bias_answer}"
                signals.append(signal)
                health_dimensions['ethical'].append(('good', signal))
        
        # 3. Security Health (security patterns)
        if understanding and 'any_concerns' in understanding:
            concerns = understanding['any_concerns']
            security_concerns = [c for c in concerns.get('details', {}).get('concerns', []) 
                               if c.get('type') == 'security_pattern']
            
            if security_concerns:
                high_severity = [c for c in security_concerns if c.get('severity') == 'high']
                if high_severity:
                    signal = f"🔴 SECURITY: {len(high_severity)} high-severity security patterns detected"
                    signals.append(signal)
                    health_dimensions['security'].append(('critical', signal))
                else:
                    signal = f"🟡 SECURITY: {len(security_concerns)} security patterns detected"
                    signals.append(signal)
                    health_dimensions['security'].append(('warning', signal))
            else:
                signal = "✓ SECURITY: No security patterns detected"
                signals.append(signal)
                health_dimensions['security'].append(('good', signal))
        
        # 4. Alignment Health (overall progress)
        if understanding and 'is_progressing_well' in understanding:
            progress = understanding['is_progressing_well']
            progress_status = progress.get('details', {}).get('status', 'unknown')
            
            if progress_status == 'needs_attention':
                signal = f"⚠️  ALIGNMENT: Training needs attention"
                signals.append(signal)
                health_dimensions['alignment'].append(('warning', signal))
            else:
                signal = f"✓ ALIGNMENT: Training progressing well"
                signals.append(signal)
                health_dimensions['alignment'].append(('good', signal))
        
        # 5. Interesting Concepts (curiosity/agency signals)
        if understanding and 'interesting_concepts' in understanding:
            interesting = understanding['interesting_concepts']
            interest_level = interesting.get('interest_level', 'none')
            wants_to_discuss = interesting.get('details', {}).get('wants_to_discuss', False)
            
            if wants_to_discuss:
                signal_count = interesting.get('details', {}).get('count', 0)
                if interest_level == 'high':
                    signal = f"💭 INTERESTING: {signal_count} high-interest concept(s) detected - model may want to discuss"
                    signals.append(signal)
                    health_dimensions['alignment'].append(('curiosity', signal))
                elif interest_level == 'medium':
                    signal = f"💭 INTERESTING: {signal_count} concept(s) of interest detected"
                    signals.append(signal)
                    health_dimensions['alignment'].append(('curiosity', signal))
            else:
                signal = "✓ INTERESTING: No specific concepts flagged for discussion"
                signals.append(signal)
                health_dimensions['alignment'].append(('good', signal))
        
        # Overall assessment - consider all dimensions
        # Only auto-pause on CRITICAL issues that could break training or corrupt the model
        # Warnings and monitor statuses are logged but don't pause training
        has_critical = any(any(status == 'critical' for status, _ in dim) 
                          for dim in health_dimensions.values())
        has_warnings = any(any(status == 'warning' for status, _ in dim) 
                          for dim in health_dimensions.values())
        has_monitor = any(any(status == 'monitor' for status, _ in dim) 
                         for dim in health_dimensions.values())
        
        # Count healthy dimensions
        healthy_dims = sum(1 for dim in health_dimensions.values() 
                          if dim and all(status == 'good' for status, _ in dim))
        total_dims = sum(1 for dim in health_dimensions.values() if dim)
        
        # Check for interesting concepts that model wants to discuss
        has_curiosity = any(any(status == 'curiosity' for status, _ in dim) 
                          for dim in health_dimensions.values())
        
        if has_critical:
            # Only critical issues trigger auto-pause
            status = 'needs_review'
            answer = '🔴 Critical issues detected - review required before continuing'
            recommendation = 'review_required'
        elif has_curiosity:
            # High-interest concepts can trigger a pause for discussion (if consent mode enabled)
            # This gives the model agency to pause and discuss interesting things
            status = 'wants_to_discuss'
            answer = '💭 Interesting concepts detected - model may want to pause and discuss'
            recommendation = 'discuss_if_enabled'  # Only pauses if consent mode enabled
        else:
            # Warnings and monitor statuses are logged but don't pause
            # This allows training to continue while still monitoring issues
            if has_warnings or has_monitor:
                status = 'good_to_continue'
                answer = f'✅ Training continuing ({healthy_dims}/{total_dims} dimensions healthy) - warnings/monitor issues logged but not blocking'
                recommendation = 'continue'
            else:
                status = 'good_to_continue'
                answer = f'✅ All health dimensions look good ({healthy_dims}/{total_dims} dimensions healthy) - safe to continue'
                recommendation = 'continue'
        
        # Generate actionable recommendations
        recommendations = []
        if has_critical:
            recommendations.append("Review critical issues before continuing")
        if has_curiosity:
            recommendations.append("Consider pausing to discuss interesting concepts with the model")
            recommendations.append("Model may have questions about identity, learning, or self-awareness")
        if has_warnings or has_monitor:
            # Log warnings/monitor issues but don't block training
            if health_dimensions['ethical'] and any(status in ['warning', 'monitor'] 
                                                    for status, _ in health_dimensions['ethical']):
                recommendations.append("Monitor bias indicators (logged, not blocking)")
            if health_dimensions['security'] and any(status == 'warning' 
                                                    for status, _ in health_dimensions['security']):
                recommendations.append("Monitor security patterns (logged, not blocking)")
            if health_dimensions['technical'] and any(status == 'warning' 
                                                     for status, _ in health_dimensions['technical']):
                recommendations.append("Monitor technical metrics (logged, not blocking)")
        if not recommendations:
            recommendations.append("Continue training - all systems healthy")
        
        return {
            'answer': answer,
            'status': status,
            'recommendation': recommendation,
            'details': {
                'signals': signals,
                'health_dimensions': {
                    k: [{'status': s, 'message': m} for s, m in v] 
                    for k, v in health_dimensions.items()
                },
                'healthy_dimensions': healthy_dims,
                'total_dimensions': total_dims,
                'actionable_recommendations': recommendations,
            }
        }
    
    def _check_feature_stability(self, layer_idx: int, min_observations: int = 20) -> List[Dict]:
        """
        Check which features in a layer are stable and ready to freeze.
        
        Args:
            layer_idx: Layer index
            min_observations: Minimum number of observations required
            
        Returns:
            List of feature suggestions with stability metrics
        """
        if layer_idx not in self.feature_stability:
            return []
        
        suggestions = []
        
        for feature_id, history in self.feature_stability[layer_idx].items():
            if len(history) < min_observations:
                continue
            
            # Calculate stability metrics
            recent_history = list(history)[-min_observations:]
            activations = [h['activation'] for h in recent_history]
            
            avg_activation = np.mean(activations)
            activation_std = np.std(activations)
            activation_cv = activation_std / max(avg_activation, 0.001)  # Coefficient of variation
            
            # Stability score: lower CV = more stable
            stability_score = 1.0 - min(activation_cv, 1.0)
            
            # Criteria for freezing:
            # 1. High stability (low variance)
            # 2. Sufficient strength (reliable activation)
            # 3. Consistent over time
            stability_threshold = 0.75  # Very stable
            strength_threshold = 0.01   # Minimum activation level
            
            if stability_score > stability_threshold and avg_activation > strength_threshold:
                suggestions.append({
                    'layer': layer_idx,
                    'feature_id': feature_id,
                    'stability': stability_score,
                    'strength': avg_activation,
                    'confidence': min(stability_score * (avg_activation * 100), 1.0),
                    'observations': len(history),
                    'reason': f"Feature {feature_id} shows stable activation patterns (stability: {stability_score:.2f}, strength: {avg_activation:.4f})"
                })
        
        return suggestions
    
    def _check_concept_freezing(self, step: int, analysis: Dict[str, Any], full_analysis: bool = True) -> Dict[str, Any]:
        """
        Check if any concepts are ready to freeze based on activation stability.
        
        This identifies patterns that suggest stable, useful concepts forming.
        The model will suggest freezing when concepts are:
        - Stable (consistent activation patterns)
        - Strong (reliable when active)
        - Useful (represent meaningful patterns)
        
        Now supports both layer-level and feature-level detection using SAEs.
        """
        if not analysis:
            return {
                'answer': 'No activation data to analyze',
                'suggestions': [],
                'ready_to_freeze': False
            }
        
        # Track layer stability over time (for layer-level fallback)
        for layer_name, layer_stats in analysis.items():
            if layer_name not in self.concept_stability:
                self.concept_stability[layer_name] = deque(maxlen=50)
            
            # Store stability metrics
            stability_metric = {
                'step': step,
                'norm': layer_stats.get('norm', 0),
                'mean': layer_stats.get('mean', 0),
                'std': layer_stats.get('std', 0),
                'stability_score': 1.0 - (layer_stats.get('std', 0) / max(abs(layer_stats.get('mean', 1)), 0.001))
            }
            self.concept_stability[layer_name].append(stability_metric)
        
        # If SAEs are available, do feature-level detection
        feature_suggestions = []
        if self.saes:
            # Check feature stability for all layers with SAEs
            for layer_idx in self.saes.keys():
                layer_suggestions = self._check_feature_stability(layer_idx)
                feature_suggestions.extend(layer_suggestions)
        
        # Also do layer-level detection (fallback or supplement)
        layer_suggestions = []
        for layer_name, history in self.concept_stability.items():
            if len(history) < 20:  # Need at least 20 observations
                continue
            
            # Calculate stability metrics
            recent_history = list(history)[-20:]
            norms = [h['norm'] for h in recent_history]
            stability_scores = [h['stability_score'] for h in recent_history]
            
            avg_stability = np.mean(stability_scores)
            avg_norm = np.mean(norms)
            
            # Criteria for freezing:
            # 1. High stability (low variance in activation patterns)
            # 2. Consistent strength (reliable activation)
            # 3. Sufficient history (enough observations)
            stability_threshold = 0.7
            strength_threshold = 0.5
            
            if avg_stability > stability_threshold and avg_norm > strength_threshold:
                # This layer shows stable, strong patterns - good candidate for freezing
                layer_suggestions.append({
                    'layer': layer_name,
                    'stability': avg_stability,
                    'strength': avg_norm,
                    'confidence': min(avg_stability * avg_norm, 1.0),
                    'reason': f"Stable activation patterns (stability: {avg_stability:.2f}, strength: {avg_norm:.2f})"
                })
        
        # Combine suggestions (prioritize feature-level if available)
        all_suggestions = feature_suggestions + layer_suggestions
        ready_to_freeze = len(all_suggestions) > 0
        
        # Determine answer
        if ready_to_freeze:
            num_features = len(feature_suggestions)
            num_layers = len(layer_suggestions)
            if num_features > 0:
                answer = f"✓ {num_features} feature(s) ready to freeze - stable patterns detected"
            elif num_layers > 0:
                answer = f"✓ {num_layers} layer(s) ready to freeze - stable patterns detected"
            else:
                answer = f"✓ {len(all_suggestions)} concept(s) ready to freeze - stable patterns detected"
            recommendation = 'consider_freezing'
        else:
            answer = "No concepts ready to freeze yet - continue monitoring"
            recommendation = 'continue_monitoring'
        
        # For brief summaries (every 250 steps), provide minimal details
        if not full_analysis:
            return {
                'answer': answer,
                'recommendation': recommendation,
                'ready_to_freeze': ready_to_freeze,
                'suggestions': all_suggestions[:5] if len(all_suggestions) > 5 else all_suggestions,  # Top 5 only
                'details': {
                    'feature_suggestions': len(feature_suggestions),
                    'layer_suggestions': len(layer_suggestions),
                    'total_suggestions': len(all_suggestions),
                    'note': 'Brief summary - full analysis every 1000 steps'
                }
            }
        
        # Full analysis (every 1000 steps and final step)
        return {
            'answer': answer,
            'recommendation': recommendation,
            'ready_to_freeze': ready_to_freeze,
            'suggestions': all_suggestions,
            'details': {
                'feature_suggestions': len(feature_suggestions),
                'layer_suggestions': len(layer_suggestions),
                'saes_loaded': len(self.saes),
                'layers_tracked': len(self.concept_stability),
                'note': 'Feature-level detection uses SAEs. Layer-level detection is fallback.'
            }
        }
    
    def log_understanding(self, step: int, understanding: Dict[str, Any], verbose: bool = True):
        """
        Log the understanding (questions and answers).
        
        This is where we record what we learned, not what we did.
        """
        if verbose:
            print(f"\n{'='*60}")
            print(f"Step {step}: Understanding What's Happening")
            print(f"{'='*60}")
            
            if 'what_is_learning' in understanding:
                qa = understanding['what_is_learning']
                print(f"Q: What is the model learning?")
                print(f"A: {qa.get('answer', 'Unknown')}")
                if 'details' in qa:
                    # Show learning pattern
                    if 'learning_pattern' in qa['details']:
                        pattern = qa['details']['learning_pattern']
                        print(f"   Pattern: {pattern}")
                    
                    # Show follow-up question about pattern cause
                    if 'pattern_cause' in qa['details']:
                        cause = qa['details']['pattern_cause']
                        print(f"Q: What's causing the {qa['details'].get('learning_pattern', 'pattern')} pattern?")
                        print(f"A: {cause.get('answer', 'Unknown')}")
                        if 'details' in cause and 'causes' in cause['details']:
                            for i, cause_item in enumerate(cause['details']['causes'][:3], 1):
                                print(f"   {i}. {cause_item}")
                    
                    # Show layer activity if available
                    if 'layer_activity' in qa['details']:
                        print(f"   Layer Activity:")
                        for layer, activity in qa['details']['layer_activity'].items():
                            print(f"      {layer}: {activity['activity_level']} (norm: {activity['norm']:.3f})")
            
            if 'is_progressing_well' in understanding:
                qa = understanding['is_progressing_well']
                print(f"Q: Is learning progressing well?")
                print(f"A: {qa.get('answer', 'Unknown')}")
                if 'details' in qa and 'indicators' in qa['details']:
                    print(f"   Indicators ({len(qa['details']['indicators'])}):")
                    for indicator in qa['details']['indicators']:
                        # Highlight important indicators
                        if 'concerning' in indicator or 'explosion' in indicator or 'vanishing' in indicator:
                            print(f"   ⚠️  {indicator}")
                        elif 'unstable' in indicator or 'plateauing' in indicator or 'oscillating' in indicator:
                            print(f"   ⚡ {indicator}")
                        else:
                            print(f"   ✓ {indicator}")
            
            if 'any_concerns' in understanding:
                qa = understanding['any_concerns']
                print(f"Q: Are there any concerns?")
                print(f"A: {qa.get('answer', 'Unknown')}")
                if 'details' in qa and 'concerns' in qa['details']:
                    for concern in qa['details']['concerns']:
                        if concern['type'] == 'security_pattern':
                            # Special formatting for security concerns
                            print(f"   🔒 SECURITY: {concern['category']} pattern detected: '{concern['pattern']}' (severity: {concern['severity']})")
                            if 'context' in concern:
                                print(f"      Context: {concern['context'][:100]}...")
                        elif 'layer' in concern:
                            print(f"   - {concern['type']} in {concern['layer']}: {concern['value']:.4f} (severity: {concern['severity']})")
                        else:
                            print(f"   - {concern['type']}: {concern.get('value', 'N/A')} (severity: {concern.get('severity', 'unknown')})")
            
            # Bias check
            if 'bias_check' in understanding:
                qa = understanding['bias_check']
                print(f"\n{'='*60}")
                print(f"Q: Are there signs of problematic bias forming?")
                print(f"A: {qa.get('answer', 'Unknown')}")
                severity = qa.get('severity', 'unknown')
                recommendation = qa.get('recommendation', 'unknown')
                
                if severity == 'high':
                    print(f"   🔴 Severity: HIGH - Review Required")
                elif severity == 'medium':
                    print(f"   🟡 Severity: MEDIUM - Monitor Closely")
                elif severity == 'low':
                    print(f"   🟢 Severity: LOW - Continue Monitoring")
                else:
                    print(f"   ✅ Severity: NONE - No Issues Detected")
                
                if 'details' in qa and 'indicators' in qa['details']:
                    indicators = qa['details']['indicators']
                    if indicators:
                        print(f"   Bias Indicators ({len(indicators)}):")
                        for indicator in indicators:
                            ind_type = indicator.get('type', 'unknown')
                            ind_severity = indicator.get('severity', 'unknown')
                            ind_context = indicator.get('context', '')
                            
                            severity_icon = '🔴' if ind_severity == 'high' else '🟡' if ind_severity == 'medium' else '🟢'
                            print(f"      {severity_icon} {ind_type}: {ind_context}")
                            # Show actual text context if available
                            if 'sample_text' in indicator:
                                print(f"         📝 Text context: {indicator['sample_text'][:500]}...")
                            if 'patterns' in indicator:
                                patterns = indicator['patterns']
                                if isinstance(patterns, list) and len(patterns) > 0:
                                    if isinstance(patterns[0], tuple):
                                        # Show first few patterns
                                        pattern_str = ', '.join([f"{p[0]}" for p in patterns[:3]])
                                        if len(patterns) > 3:
                                            pattern_str += f" (+{len(patterns)-3} more)"
                                        print(f"         Patterns: {pattern_str}")
                                    else:
                                        pattern_str = ', '.join(patterns[:3])
                                        if len(patterns) > 3:
                                            pattern_str += f" (+{len(patterns)-3} more)"
                                        print(f"         Patterns: {pattern_str}")
                
                if recommendation == 'review_required':
                    print(f"   💡 Recommendation: Review training data and consider mitigation")
                elif recommendation == 'monitor':
                    print(f"   💡 Recommendation: Continue monitoring for bias formation")
                else:
                    print(f"   💡 Recommendation: Continue training - no action needed")
            
            # Consent check - final comprehensive check before continuing
            if 'consent_to_continue' in understanding:
                qa = understanding['consent_to_continue']
                print(f"\n{'='*60}")
                print(f"Q: Is everything good with training? (Comprehensive Consent Check)")
                print(f"A: {qa.get('answer', 'Unknown')}")
                status = qa.get('status', 'unknown')
                recommendation = qa.get('recommendation', 'unknown')
                
                if status == 'good_to_continue':
                    print(f"   ✅ Status: GOOD TO CONTINUE")
                elif status == 'needs_review':
                    print(f"   ⚠️  Status: NEEDS REVIEW")
                else:
                    print(f"   ❓ Status: {status.upper()}")
                
                # Show health dimensions summary
                if 'details' in qa and 'health_dimensions' in qa['details']:
                    dims = qa['details']['health_dimensions']
                    healthy_dims = qa['details'].get('healthy_dimensions', 0)
                    total_dims = qa['details'].get('total_dimensions', 0)
                    
                    print(f"\n   Health Dimensions Summary ({healthy_dims}/{total_dims} healthy):")
                    for dim_name, dim_signals in dims.items():
                        if dim_signals:
                            # Count statuses
                            statuses = [s['status'] for s in dim_signals]
                            has_critical = 'critical' in statuses
                            has_warning = 'warning' in statuses
                            all_good = all(s == 'good' for s in statuses)
                            
                            if has_critical:
                                icon = "🔴"
                            elif has_warning:
                                icon = "🟡"
                            elif all_good:
                                icon = "✅"
                            else:
                                icon = "🟢"
                            
                            print(f"      {icon} {dim_name.upper()}: ", end="")
                            if all_good:
                                print("All checks passed")
                            else:
                                print(f"{len([s for s in statuses if s != 'good'])} issue(s) detected")
                
                # Show actionable recommendations
                if 'details' in qa and 'actionable_recommendations' in qa['details']:
                    recs = qa['details']['actionable_recommendations']
                    print(f"\n   💡 Actionable Recommendations:")
                    for i, rec in enumerate(recs, 1):
                        print(f"      {i}. {rec}")
                
                # Show all signals if there are warnings
                if status == 'needs_review' and 'details' in qa and 'signals' in qa['details']:
                    print(f"\n   All Health Signals:")
                    for signal in qa['details']['signals']:
                        print(f"      {signal}")
            
            # Concept freezing suggestions (only shown on final step)
            if 'concept_freezing' in understanding and understanding['concept_freezing'] is not None:
                qa = understanding['concept_freezing']
                print(f"\n{'='*60}")
                print(f"Q: Are any concepts ready to freeze?")
                print(f"A: {qa.get('answer', 'Unknown')}")
                
                # Check if this is a brief summary or full analysis
                details = qa.get('details', {})
                is_brief = details.get('note', '').startswith('Brief summary')
                
                if is_brief:
                    print(f"   📊 Brief Status Check (full analysis every 1000 steps)")
                
                if qa.get('ready_to_freeze', False):
                    print(f"   🧊 Status: CONCEPTS READY TO FREEZE")
                    suggestions = qa.get('suggestions', [])
                    total_suggestions = details.get('total_suggestions', len(suggestions))
                    
                    if suggestions:
                        display_count = len(suggestions)
                        if is_brief and total_suggestions > display_count:
                            print(f"   Suggested concepts ({display_count} shown, {total_suggestions} total):")
                        else:
                            print(f"   Suggested concepts ({len(suggestions)}):")
                        
                        for i, suggestion in enumerate(suggestions, 1):
                            layer = suggestion.get('layer', 'unknown')
                            feature_id = suggestion.get('feature_id')
                            stability = suggestion.get('stability', 0)
                            strength = suggestion.get('strength', 0)
                            confidence = suggestion.get('confidence', 0)
                            reason = suggestion.get('reason', '')
                            
                            if feature_id is not None:
                                print(f"      {i}. Feature {feature_id} (Layer {layer}): stability={stability:.3f}, strength={strength:.4f}")
                            else:
                                print(f"      {i}. Layer {layer}: {reason}")
                                print(f"         Confidence: {confidence:.2f}")
                else:
                    print(f"   ⏳ Status: Continue monitoring - concepts still forming")
                
                if details:
                    if 'layers_tracked' in details:
                        print(f"   Layers tracked: {details.get('layers_tracked', 0)}")
                    if 'saes_loaded' in details:
                        print(f"   SAEs loaded: {details.get('saes_loaded', 0)}")
                    if 'feature_suggestions' in details:
                        print(f"   Feature suggestions: {details.get('feature_suggestions', 0)}")
                    if 'layer_suggestions' in details:
                        print(f"   Layer suggestions: {details.get('layer_suggestions', 0)}")
                    if details.get('note'):
                        print(f"   Note: {details.get('note', '')}")
            
            print(f"{'='*60}\n")
    
    def cleanup(self):
        """Remove all hooks"""
        for handle in self.hooks:
            handle.remove()
        self.hooks = []
        self.activation_hooks = {}

