import torch
import torch.nn.functional as F
import numpy as np

class ScoreCAM:
    """
    Implementación de Score-CAM para generar mapas de activación sin gradientes.
    Ideal para alta fidelidad espacial en imágenes médicas.
    """
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.model.eval()
        self.activations = None
        
        # Hook para capturar las activaciones en el pase hacia adelante (forward)
        def hook_fn(module, input, output):
            self.activations = output
        self.hook = self.target_layer.register_forward_hook(hook_fn)

    def generate(self, input_tensor, target_class=None, batch_size=32):
        """
        Genera el mapa de calor Score-CAM (Wang et al., 2020) usando evaluación
        en lotes (mini-batches) sobre las activaciones reales del modelo.
        input_tensor: Tensor de imagen (1, C, H, W) preprocesado.
        """
        device = input_tensor.device
        b, c, h, w = input_tensor.size()

        # 1. Forward pass inicial para obtener las activaciones y la clase predicha
        with torch.no_grad():
            logits = self.model(input_tensor)
            if target_class is None:
                target_class = logits.argmax(dim=1).item()

        activations = self.activations  # (1, num_channels, H_map, W_map)
        num_channels = activations.size(1)

        # 2. Upsample de las activaciones a la resolución de entrada (H, W)
        upsampled_activations = F.interpolate(
            activations, size=(h, w), mode='bilinear', align_corners=False
        )  # (1, C_act, H, W)

        # Normalización Min-Max por canal en paralelo
        act_flat = upsampled_activations.view(num_channels, -1)
        min_vals = act_flat.min(dim=1, keepdim=True)[0].view(num_channels, 1, 1)
        max_vals = act_flat.max(dim=1, keepdim=True)[0].view(num_channels, 1, 1)
        denom = max_vals - min_vals
        norm_masks = torch.where(
            denom > 1e-7,
            (upsampled_activations.squeeze(0) - min_vals) / (denom + 1e-7),
            torch.zeros_like(upsampled_activations.squeeze(0)),
        )  # (C_act, H, W)

        # 3. Fase de Evaluación (Score) por lotes para acelerar sin alterar el resultado
        scores = torch.zeros(num_channels, device=device)
        with torch.no_grad():
            for start in range(0, num_channels, batch_size):
                end = min(start + batch_size, num_channels)
                masks_batch = norm_masks[start:end].unsqueeze(1)  # (B_m, 1, H, W)
                masked_inputs = input_tensor * masks_batch        # (B_m, C, H, W)
                masked_logits = self.model(masked_inputs)
                probs = F.softmax(masked_logits, dim=1)[:, target_class]
                scores[start:end] = probs

        # 4. Combinación lineal ponderada por el score de cada canal + ReLU
        weights = scores.view(1, num_channels, 1, 1)
        score_saliency_map = (weights * upsampled_activations).sum(dim=1, keepdim=True)
        score_saliency_map = F.relu(score_saliency_map)

        # 5. Normalización final [0, 1]
        min_val = score_saliency_map.min()
        max_val = score_saliency_map.max()
        score_saliency_map = (score_saliency_map - min_val) / (max_val - min_val + 1e-7)

        return score_saliency_map.squeeze().cpu().numpy()

    def remove_hook(self):
        self.hook.remove()
