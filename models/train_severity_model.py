import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from pathlib import Path
from severity_model import SeverityClassifier

def generate_synthetic_data(num_samples=1200):
    """Generates synthetic telemetry features and maps them to severity classes:
    0: LOW, 1: MEDIUM, 2: HIGH, 3: CRITICAL
    """
    X = []
    y = []
    
    for _ in range(num_samples):
        # Choose a class profile randomly
        profile = np.random.choice([0, 1, 2, 3])
        
        if profile == 0:  # LOW
            latency = np.random.uniform(0.01, 0.15)
            error_rate = np.random.uniform(0.0, 0.01)
            gpu_mem = np.random.uniform(0.1, 0.6)
            queue = float(np.random.randint(0, 5))
            restarts = 0.0
            deploy = float(np.random.choice([0.0, 1.0], p=[0.8, 0.2]))
            drift = 0.0
            
        elif profile == 1:  # MEDIUM
            latency = np.random.uniform(0.5, 1.8)
            error_rate = np.random.uniform(0.01, 0.08)
            gpu_mem = np.random.uniform(0.7, 0.95)
            queue = float(np.random.randint(10, 30))
            restarts = 0.0
            deploy = 0.0
            drift = 1.0
            
        elif profile == 2:  # HIGH
            is_oom = np.random.choice([True, False])
            if is_oom:
                latency = np.random.uniform(1.0, 2.5)
                error_rate = np.random.uniform(0.1, 0.4)
                gpu_mem = np.random.uniform(0.95, 1.0)
                queue = float(np.random.randint(50, 150))
                restarts = float(np.random.choice([0.0, 1.0]))
                deploy = 0.0
                drift = 0.0
            else:
                latency = np.random.uniform(2.0, 4.0)
                error_rate = np.random.uniform(0.0, 0.05)
                gpu_mem = np.random.uniform(0.9, 1.0)
                queue = float(np.random.randint(20, 60))
                restarts = 0.0
                deploy = 1.0
                drift = 0.0
            
        else:  # CRITICAL
            is_crashloop = np.random.choice([True, False])
            if is_crashloop:
                latency = 0.0
                error_rate = 1.0
                gpu_mem = np.random.uniform(0.0, 0.1)
                queue = 0.0
                restarts = float(np.random.randint(2, 8))
                deploy = 1.0
                drift = 0.0
            else:
                latency = np.random.uniform(0.01, 0.2)
                error_rate = np.random.uniform(0.35, 0.8)
                gpu_mem = np.random.uniform(0.2, 0.6)
                queue = 0.0
                restarts = 0.0
                deploy = 1.0
                drift = 0.0
                
        X.append([latency, error_rate, gpu_mem, queue, restarts, deploy, drift])
        y.append(profile)
        
    return torch.tensor(X, dtype=torch.float32), torch.tensor(y, dtype=torch.long)

def train_model():
    print("Generating synthetic dataset...")
    X, y = generate_synthetic_data(1800)
    
    # Simple split
    split = int(1800 * 0.8)
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]
    
    model = SeverityClassifier()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.01)
    
    epochs = 100
    print("Training PyTorch severity classifier MLP...")
    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad()
        outputs = model(X_train)
        loss = criterion(outputs, y_train)
        loss.backward()
        optimizer.step()
        
        if (epoch + 1) % 10 == 0:
            model.eval()
            with torch.no_grad():
                val_outputs = model(X_val)
                val_loss = criterion(val_outputs, y_val)
                _, preds = torch.max(val_outputs, 1)
                accuracy = (preds == y_val).sum().item() / len(y_val)
            print(f"Epoch {epoch+1}/{epochs} | Train Loss: {loss.item():.4f} | Val Loss: {val_loss.item():.4f} | Val Acc: {accuracy*100:.2f}%")
            
    # Save the trained model weights
    model_path = Path(__file__).resolve().parent / "severity_model.pth"
    torch.save(model.state_dict(), model_path)
    print(f"Successfully saved trained model parameters to: {model_path}")

if __name__ == "__main__":
    train_model()
