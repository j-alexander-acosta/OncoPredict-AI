import sys
import json
import os
import time
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.transforms as transforms
import torchvision.models as models
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.cm as cm

from xai_modules.score_cam import ScoreCAM
from xai_modules.quantitative_metrics import calculate_deletion_auc


def load_model_and_layer(model_path, device):
    fname = os.path.basename(model_path).lower()
    state_dict = torch.load(model_path, map_location=device)

    # Modelos unificados SIPaKMeD (fair_*_sipakmed.pth)
    if fname.startswith("fair_"):
        num_classes = 5
        if "efficientnet_b0" in fname:
            pt_model = models.efficientnet_b0(weights=None)
            in_f = pt_model.classifier[1].in_features
            pt_model.classifier = nn.Sequential(nn.Dropout(0.3), nn.Linear(in_f, num_classes))
            target_layer = pt_model.features[-1]
            img_size = 224
        elif "resnet50" in fname:
            pt_model = models.resnet50(weights=None)
            in_f = pt_model.fc.in_features
            pt_model.fc = nn.Sequential(nn.Dropout(0.3), nn.Linear(in_f, num_classes))
            target_layer = pt_model.layer4[-1]
            img_size = 224
        elif "inceptionv3" in fname:
            pt_model = models.inception_v3(weights=None, aux_logits=True)
            in_f = pt_model.fc.in_features
            pt_model.fc = nn.Sequential(nn.Dropout(0.3), nn.Linear(in_f, num_classes))
            if pt_model.AuxLogits is not None:
                aux_in = pt_model.AuxLogits.fc.in_features
                pt_model.AuxLogits.fc = nn.Linear(aux_in, num_classes)
            target_layer = pt_model.Mixed_7c
            img_size = 299
        elif "mobilenet" in fname:
            pt_model = models.mobilenet_v2(weights=None)
            in_f = pt_model.classifier[1].in_features
            pt_model.classifier = nn.Sequential(nn.Dropout(0.3), nn.Linear(in_f, num_classes))
            target_layer = pt_model.features[-1]
            img_size = 224
        elif "alexnet" in fname:
            pt_model = models.alexnet(weights=None)
            in_f = pt_model.classifier[6].in_features
            pt_model.classifier[6] = nn.Sequential(nn.Dropout(0.3), nn.Linear(in_f, num_classes))
            target_layer = pt_model.features[-1]
            img_size = 224
        else:
            raise ValueError(f"Arquitectura fair_* no soportada: {fname}")
    else:
        # Compatibilidad con modelos legacy (colposcopía / Herlev)
        img_size = 224
        if "efficientnet_b0" in fname:
            num_classes = state_dict['classifier.1.3.weight'].shape[0]
            pt_model = models.efficientnet_b0(weights=None)
            num_ftrs = pt_model.classifier[1].in_features
            pt_model.classifier[1] = nn.Sequential(
                nn.Linear(num_ftrs, 512),
                nn.ReLU(),
                nn.Dropout(0.4),
                nn.Linear(512, num_classes)
            )
            target_layer = pt_model.features[-1]
        else:
            num_classes = state_dict['classifier.6.weight'].shape[0]
            pt_model = models.alexnet(weights=None)
            pt_model.classifier[4] = nn.Linear(4096, 1024)
            pt_model.classifier[6] = nn.Linear(1024, num_classes)
            target_layer = pt_model.features[-1]

    pt_model.load_state_dict(state_dict)
    pt_model.to(device)
    pt_model.eval()
    return pt_model, target_layer, img_size


def infer(model_path, image_path):
    try:
        device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
        pt_model, target_layer, img_size = load_model_and_layer(model_path, device)

        img = Image.open(image_path).convert('RGB')
        transform = transforms.Compose([
            transforms.Resize((img_size, img_size)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        img_tensor = transform(img).unsqueeze(0).to(device)

        with torch.no_grad():
            outputs = pt_model(img_tensor)
            probs = F.softmax(outputs, dim=1)[0]
            m_idx = int(torch.argmax(probs).item())
            m_prob = float(probs[m_idx].item())

        # Generar mapa Score-CAM real + Deletion AUC para TODAS las arquitecturas
        xai_info = None
        try:
            score_cam = ScoreCAM(pt_model, target_layer)
            saliency_map = score_cam.generate(img_tensor, target_class=m_idx, batch_size=64)
            score_cam.remove_hook()

            saliency_map_tensor = torch.tensor(saliency_map, device=device)
            auc_score = calculate_deletion_auc(pt_model, img_tensor, saliency_map_tensor, m_idx, steps=50)

            output_dir = os.path.join(os.path.dirname(__file__), 'static', 'outputs')
            os.makedirs(output_dir, exist_ok=True)
            filename = f"xai_{int(time.time() * 1000)}.png"
            out_path = os.path.join(output_dir, filename)

            heatmap = np.uint8(255 * cm.jet(saliency_map)[..., :3])
            heatmap_img = Image.fromarray(heatmap).resize(img.size, Image.BILINEAR)
            blended = Image.blend(img.convert('RGB'), heatmap_img, alpha=0.5)
            blended.save(out_path)

            xai_info = {
                "auc": round(float(auc_score), 4),
                "image_url": f"/static/outputs/{filename}"
            }
        except Exception:
            xai_info = None

        print(json.dumps({"success": True, "idx": m_idx, "prob": m_prob, "xai": xai_info}))
    except Exception as e:
        print(json.dumps({"success": False, "error": str(e)}))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(json.dumps({"success": False, "error": "Invalid arguments"}))
        sys.exit(1)
    infer(sys.argv[1], sys.argv[2])
