import torch
import torch.nn.functional as F
import numpy as np


class GradCAM:
    """
    Implementación de Grad-CAM (Selvaraju et al., 2017) para generar mapas de
    activación ponderados por gradientes desde una capa convolucional objetivo.
    """

    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.model.eval()
        self.activations = None
        self.gradients = None

        def forward_hook(module, inp, out):
            self.activations = out.detach()

        def backward_hook(module, grad_in, grad_out):
            self.gradients = grad_out[0].detach()

        self.fwd_hook = self.target_layer.register_forward_hook(forward_hook)
        self.bwd_hook = self.target_layer.register_full_backward_hook(backward_hook)

    def generate(self, input_tensor, target_class=None):
        """
        Genera el mapa de calor Grad-CAM normalizado en [0, 1] con tamaño (H, W).
        """
        b, c, h, w = input_tensor.size()
        self.model.zero_grad()

        logits = self.model(input_tensor)
        if target_class is None:
            target_class = logits.argmax(dim=1).item()

        score = logits[0, target_class]
        score.backward()

        # Global Average Pooling sobre los gradientes espaciales -> pesos por canal
        weights = self.gradients.mean(dim=(2, 3), keepdim=True)  # (1, C, 1, 1)
        cam = (weights * self.activations).sum(dim=1, keepdim=True)  # (1, 1, H_m, W_m)
        cam = F.relu(cam)

        cam = F.interpolate(cam, size=(h, w), mode="bilinear", align_corners=False)
        min_val = cam.min()
        max_val = cam.max()
        cam = (cam - min_val) / (max_val - min_val + 1e-7)

        return cam.squeeze().cpu().numpy()

    def remove_hooks(self):
        self.fwd_hook.remove()
        self.bwd_hook.remove()
