"""
Sparse Autoencoder (SAE) for nanoChat

Adapted from reference implementation for nanoChat model architecture.
Supports training SAEs on nanoChat model activations to identify interpretable features.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader
from typing import Optional, Tuple
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class SparseAutoencoder(nn.Module):
    """
    Sparse Autoencoder for extracting interpretable features from model activations.
    
    Architecture:
    - Encoder: Linear(input_dim → hidden_dim) + ReLU
    - Decoder: Linear(hidden_dim → input_dim) + Sigmoid
    - Sparsity loss: L1 norm of hidden activations
    
    Args:
        input_dim: Dimension of input activations (e.g., 768 for nanoChat d12)
        hidden_dim: Dimension of feature space (e.g., 4096)
        sparsity_target: Target sparsity level (default: 0.01)
        sparsity_weight: Weight for sparsity loss (default: 0.1)
    """
    
    def __init__(
        self,
        input_dim: int,
        hidden_dim: int,
        sparsity_target: float = 0.01,
        sparsity_weight: float = 0.1
    ):
        super(SparseAutoencoder, self).__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.sparsity_target = sparsity_target
        self.sparsity_weight = sparsity_weight
        
        # Encoder: compresses input to sparse feature space
        self.encoder = nn.Linear(input_dim, hidden_dim, bias=False)
        
        # Decoder: reconstructs input from features
        self.decoder = nn.Linear(hidden_dim, input_dim, bias=False)
        
        logger.info(f"SparseAutoencoder initialized: input_dim={input_dim}, hidden_dim={hidden_dim}")
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass through SAE.
        
        Args:
            x: Input activations [batch_size, input_dim]
            
        Returns:
            reconstruction: Reconstructed activations [batch_size, input_dim]
            hidden: Sparse feature activations [batch_size, hidden_dim]
        """
        # Encode: compress to sparse features
        hidden = F.relu(self.encoder(x))
        
        # Decode: reconstruct from features
        reconstruction = torch.sigmoid(self.decoder(hidden))
        
        return reconstruction, hidden
    
    def sparsity_loss(self, hidden_activations: torch.Tensor) -> torch.Tensor:
        """
        Compute L1 sparsity loss on hidden activations.
        
        Args:
            hidden_activations: Feature activations [batch_size, hidden_dim]
            
        Returns:
            Sparsity loss (scalar)
        """
        # L1 norm per sample, then average
        l1_norm_per_sample = torch.norm(hidden_activations, p=1, dim=1)
        return self.sparsity_weight * l1_norm_per_sample.mean()
    
    def get_active_features(
        self,
        x: torch.Tensor,
        threshold: float = 1e-4
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Get active features for input activations.
        
        Args:
            x: Input activations [batch_size, input_dim]
            threshold: Activation threshold for "active" features
            
        Returns:
            active_indices: Indices of active features [num_active]
            active_values: Values of active features [num_active]
        """
        with torch.no_grad():
            _, hidden = self.forward(x)
            
            # Find active features (above threshold)
            active_mask = hidden > threshold
            active_indices = active_mask.nonzero(as_tuple=True)[1]
            active_values = hidden[active_mask]
            
            return active_indices, active_values


def normalize_activations(
    activations: torch.Tensor,
    epsilon: float = 1e-6
) -> torch.Tensor:
    """
    L2 normalize activations.
    
    Args:
        activations: Activation tensor [num_samples, activation_dim]
        epsilon: Small value to prevent division by zero
        
    Returns:
        Normalized activations [num_samples, activation_dim]
    """
    # L2 norm per sample
    norms = torch.norm(activations, p=2, dim=1, keepdim=True)
    normalized = activations / (norms + epsilon)
    return normalized


def create_activation_dataloader(
    activations: torch.Tensor,
    batch_size: int = 32,
    shuffle: bool = True,
    normalize: bool = True
) -> DataLoader:
    """
    Create DataLoader from activation tensor.
    
    Args:
        activations: Activation tensor [num_samples, activation_dim]
        batch_size: Batch size for DataLoader
        shuffle: Whether to shuffle data
        normalize: Whether to L2 normalize activations
        
    Returns:
        DataLoader for training SAE
    """
    device = activations.device
    
    # Normalize if requested
    if normalize:
        activations = normalize_activations(activations)
        logger.info(f"Normalized activations: shape={activations.shape}")
    
    # Create dataset and dataloader
    dataset = TensorDataset(activations)
    # Only pin memory if data is on CPU and target device is CUDA
    pin_memory = (activations.device.type == 'cpu' and device.type == 'cuda')
    dataloader = DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        pin_memory=pin_memory
    )
    
    logger.info(f"Created DataLoader: {len(dataloader)} batches, batch_size={batch_size}")
    return dataloader


def train_sae(
    model: SparseAutoencoder,
    dataloader: DataLoader,
    num_epochs: int = 1000,
    learning_rate: float = 0.001,
    device: Optional[torch.device] = None,
    log_every: int = 100
) -> list:
    """
    Train SAE model.
    
    Args:
        model: SparseAutoencoder to train
        dataloader: DataLoader with normalized activations
        num_epochs: Number of training epochs
        learning_rate: Learning rate for optimizer
        device: Device to train on (default: same as model)
        log_every: Log loss every N epochs
        
    Returns:
        List of average losses per epoch
    """
    if device is None:
        device = next(model.parameters()).device
    
    model = model.to(device)
    model.train()
    
    # Optimizer and loss
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    criterion = nn.MSELoss()
    
    losses = []
    logger.info(f"Starting SAE training: {num_epochs} epochs, lr={learning_rate}")
    
    for epoch in range(num_epochs):
        epoch_total_loss = 0.0
        num_batches = 0
        
        for batch_idx, (batch_data,) in enumerate(dataloader):
            batch_x = batch_data.to(device)
            
            optimizer.zero_grad()
            
            # Forward pass
            reconstruction, hidden = model(batch_x)
            
            # Reconstruction loss
            reconstruction_loss = criterion(reconstruction, batch_x)
            
            # Sparsity loss
            sparsity_loss = model.sparsity_loss(hidden)
            
            # Total loss
            total_loss = reconstruction_loss + sparsity_loss
            epoch_total_loss += total_loss.item()
            num_batches += 1
            
            # Backward pass
            total_loss.backward()
            optimizer.step()
        
        avg_epoch_loss = epoch_total_loss / num_batches if num_batches > 0 else 0.0
        losses.append(avg_epoch_loss)
        
        if (epoch + 1) % log_every == 0:
            logger.info(
                f"Epoch [{epoch+1}/{num_epochs}], "
                f"Loss: {avg_epoch_loss:.6f} "
                f"(recon: {reconstruction_loss.item():.6f}, "
                f"sparse: {sparsity_loss.item():.6f})"
            )
    
    logger.info("SAE training complete.")
    return losses


def load_sae(
    model_path: str,
    input_dim: int,
    hidden_dim: int,
    sparsity_target: float = 0.01,
    sparsity_weight: float = 0.1,
    device: Optional[torch.device] = None
) -> SparseAutoencoder:
    """
    Load trained SAE from checkpoint.
    
    Args:
        model_path: Path to saved SAE weights
        input_dim: Input dimension (must match saved model)
        hidden_dim: Hidden dimension (must match saved model)
        sparsity_target: Sparsity target (for compatibility)
        sparsity_weight: Sparsity weight (for compatibility)
        device: Device to load model on
        
    Returns:
        Loaded SparseAutoencoder in eval mode
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # Create model
    model = SparseAutoencoder(
        input_dim=input_dim,
        hidden_dim=hidden_dim,
        sparsity_target=sparsity_target,
        sparsity_weight=sparsity_weight
    )
    model.to(device)
    
    # Load weights
    try:
        state_dict = torch.load(model_path, map_location=device, weights_only=True)
        model.load_state_dict(state_dict)
        model.eval()
        logger.info(f"Loaded SAE from {model_path}")
        return model
    except FileNotFoundError:
        logger.error(f"SAE model not found: {model_path}")
        raise
    except Exception as e:
        logger.error(f"Error loading SAE: {e}")
        raise

