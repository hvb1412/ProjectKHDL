import torch
from torch import nn


class FeatureTokenizer(nn.Module):
    def __init__(self, n_features, d_token):
        super().__init__()
        self.weight = nn.Parameter(torch.empty(n_features, d_token))
        self.bias = nn.Parameter(torch.zeros(n_features, d_token))
        self.feature_embedding = nn.Parameter(torch.empty(n_features, d_token))
        nn.init.xavier_uniform_(self.weight)
        nn.init.xavier_uniform_(self.feature_embedding)

    def forward(self, features):
        values = features.unsqueeze(-1) * self.weight.unsqueeze(0)
        return values + self.bias.unsqueeze(0) + self.feature_embedding.unsqueeze(0)


class FTTransformerClassifier(nn.Module):
    def __init__(self, n_features, d_token=48, n_heads=4, n_layers=2, dropout=0.20):
        super().__init__()
        self.tokenizer = FeatureTokenizer(n_features, d_token)
        self.cls_token = nn.Parameter(torch.zeros(1, 1, d_token))
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_token,
            nhead=n_heads,
            dim_feedforward=d_token * 4,
            dropout=dropout,
            activation="gelu",
            batch_first=True,
            norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(
            encoder_layer, num_layers=n_layers, enable_nested_tensor=False
        )
        self.head = nn.Sequential(
            nn.LayerNorm(d_token),
            nn.Linear(d_token, d_token),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_token, 1),
        )

    def forward(self, features):
        tokens = self.tokenizer(features)
        cls_token = self.cls_token.expand(features.size(0), -1, -1)
        encoded = self.encoder(torch.cat([cls_token, tokens], dim=1))
        return self.head(encoded[:, 0])
